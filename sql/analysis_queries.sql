
-- ZIPPTO NIGHT OWL ANALYTICS
-- AccioJob India AI Open Round 2
-- SQL evidence for the 12 business questions
-- Run from the project root using DuckDB.

-- 1. Load cleaned datasets as views

CREATE OR REPLACE VIEW delivered AS
SELECT * FROM read_csv_auto('data/processed/delivered_orders.csv');

CREATE OR REPLACE VIEW refunds AS
SELECT * FROM read_csv_auto('data/processed/refunds.csv');

CREATE OR REPLACE VIEW stores AS
SELECT * FROM read_csv_auto('data/raw/stores.csv');

CREATE OR REPLACE VIEW rider_costs AS
SELECT * FROM read_csv_auto('data/raw/cost_rider_by_hour.csv');

CREATE OR REPLACE VIEW assignments AS
SELECT * FROM read_csv_auto('data/raw/experiment_assignment.csv');

CREATE OR REPLACE VIEW raw_orders AS
SELECT *
FROM read_csv_auto(
    'data/raw/orders.csv',
    all_varchar = TRUE
);

-- Q1. Total cleaned delivered orders

SELECT COUNT(*) AS delivered_orders
FROM delivered;

-- Q2. Net GMV by city since launch

SELECT
    city,
    ROUND(SUM(gmv) + COALESCE((
        SELECT SUM(r.gmv)
        FROM refunds r
        WHERE r.city = d.city
          AND r.since_launch = TRUE
    ), 0), 2) AS net_gmv
FROM delivered d
WHERE since_launch = TRUE
GROUP BY city
ORDER BY net_gmv DESC;

-- Q3. Night-order share since launch

SELECT
    COUNT(*) FILTER (WHERE hour BETWEEN 0 AND 3) AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE hour BETWEEN 0 AND 3)
        / COUNT(*), 2
    ) AS night_order_share_pct
FROM delivered
WHERE since_launch = TRUE;

-- Q4. Average order value: Night vs Day

SELECT
    CASE WHEN hour BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
    COUNT(*) AS orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS aov
FROM delivered
WHERE since_launch = TRUE
GROUP BY
    CASE WHEN hour BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END
ORDER BY 1;

-- Q5. On-time delivery percentage: Night vs Day

SELECT
    CASE WHEN hour BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
    COUNT(*) AS orders,
    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / COUNT(*), 2
    ) AS on_time_pct
FROM delivered
WHERE since_launch = TRUE
GROUP BY
    CASE WHEN hour BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END
ORDER BY 1;

-- Q6. Contribution margin: Night vs Day
-- Includes all night-enabled store-nights, including zero-order nights.

WITH parameters AS (
    SELECT
        0.22 AS gross_margin,
        7.0 AS packaging_cost,
        2300.0 AS store_night_cost,
        DATE '2026-09-28' AS launch_date,
        DATE '2026-11-23' AS last_date
),
night_store_cost AS (
    SELECT
        COUNT(*) * (
            SELECT COUNT(*)
            FROM generate_series(
                (SELECT launch_date FROM parameters),
                (SELECT last_date FROM parameters),
                INTERVAL 1 DAY
            )
        ) * (SELECT store_night_cost FROM parameters) AS total_cost
    FROM stores
    WHERE night_enabled = TRUE
),
variable_margin AS (
    SELECT
        CASE WHEN d.hour BETWEEN 0 AND 3
             THEN 'Night' ELSE 'Day' END AS period,
        COUNT(*) AS orders,
        SUM(
            (d.gmv - d.discount) *
            (SELECT gross_margin FROM parameters)
            + d.delivery_fee
        ) AS net_revenue,
        SUM(
            (d.gmv - d.discount) *
            (SELECT gross_margin FROM parameters)
            + d.delivery_fee
            - rc.rider_cost_per_order
            - (SELECT packaging_cost FROM parameters)
        ) AS variable_contribution
    FROM delivered d
    JOIN rider_costs rc ON d.hour = rc.hour
    WHERE d.since_launch = TRUE
       GROUP BY
        CASE WHEN d.hour BETWEEN 0 AND 3
             THEN 'Night' ELSE 'Day' END
)
SELECT
    v.period,
    v.orders,
    ROUND(v.net_revenue, 2) AS net_revenue,
    ROUND(v.variable_contribution, 2) AS variable_contribution,
    ROUND(
        CASE WHEN v.period = 'Night'
             THEN n.total_cost ELSE 0 END, 2
    ) AS night_store_cost,
    ROUND(
        v.variable_contribution -
        CASE WHEN v.period = 'Night'
             THEN n.total_cost ELSE 0 END, 2
    ) AS total_contribution,
    ROUND(
        (
            v.variable_contribution -
            CASE WHEN v.period = 'Night'
                 THEN n.total_cost ELSE 0 END
        ) / v.orders, 2
    ) AS contribution_per_order
FROM variable_margin v
CROSS JOIN night_store_cost n
ORDER BY v.period;

-- Q7. City-wise night contribution margin

WITH city_variable AS (
    SELECT
        d.city,
        COUNT(*) AS night_orders,
        SUM(
            (d.gmv - d.discount) * 0.22
            + d.delivery_fee
            - rc.rider_cost_per_order
            - 7.0
        ) AS variable_contribution
    FROM delivered d
    JOIN rider_costs rc ON d.hour = rc.hour
    WHERE d.since_launch = TRUE
      AND d.hour BETWEEN 0 AND 3
    GROUP BY d.city
),
city_store_cost AS (
    SELECT
        city,
        COUNT(*) AS enabled_stores,
        COUNT(*) * 57 * 2300.0 AS night_store_cost
    FROM stores
    WHERE night_enabled = TRUE
    GROUP BY city
)
SELECT
    v.city,
    v.night_orders,
    ROUND(v.variable_contribution, 2) AS variable_contribution,
    s.enabled_stores,
    s.night_store_cost,
    ROUND(
        v.variable_contribution - s.night_store_cost, 2
    ) AS total_contribution,
    ROUND(
        (v.variable_contribution - s.night_store_cost)
        / v.night_orders, 2
    ) AS contribution_per_night_order
FROM city_variable v
JOIN city_store_cost s ON v.city = s.city
ORDER BY contribution_per_night_order ASC;

-- Q8. Repeat-customer rate among night customers

WITH customer_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered
    WHERE since_launch = TRUE
      AND hour BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE night_orders >= 2)
        / COUNT(*), 2
    ) AS repeat_rate_pct
FROM customer_orders;

-- Q9. Refund rate: Night vs Day
-- Refunds are classified using the original delivered order's hour.

WITH original_orders AS (
    SELECT
        order_id,
        CASE WHEN hour BETWEEN 0 AND 3
             THEN 'Night' ELSE 'Day' END AS period
    FROM delivered
    WHERE since_launch = TRUE
),
refund_summary AS (
    SELECT
        o.period,
        SUM(r.gmv) AS refund_gmv
    FROM refunds r
    JOIN original_orders o
      ON REPLACE(r.order_id, '-R', '') = o.order_id
    WHERE r.since_launch = TRUE
    GROUP BY o.period
),
delivered_summary AS (
    SELECT
        CASE WHEN hour BETWEEN 0 AND 3
             THEN 'Night' ELSE 'Day' END AS period,
        SUM(gmv) AS delivered_gmv
    FROM delivered
    WHERE since_launch = TRUE
    GROUP BY
        CASE WHEN hour BETWEEN 0 AND 3
             THEN 'Night' ELSE 'Day' END
)

SELECT
    d.period,
    ROUND(d.delivered_gmv, 2) AS delivered_gmv,
    ROUND(COALESCE(r.refund_gmv, 0), 2) AS refund_gmv,
    ROUND(
        100.0 * ABS(COALESCE(r.refund_gmv, 0))
        / d.delivered_gmv, 2
    ) AS refund_rate_pct
FROM delivered_summary d
LEFT JOIN refund_summary r ON d.period = r.period
ORDER BY d.period;

-- Q10. Duplicate rows removed
-- Counts extra rows beyond the first occurrence of each order ID.

SELECT
    SUM(duplicate_count - 1) AS duplicate_rows_removed
FROM (
    SELECT COUNT(*) AS duplicate_count
    FROM raw_orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
) duplicates;

-- Q11. Raw UTC timestamp rows

SELECT
    COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE CAST(created_at AS VARCHAR) LIKE '%Z';

-- Q12. Free-delivery experiment:
-- Orders per assigned user and treatment lift.

WITH user_orders AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COUNT(d.order_id) AS night_orders
    FROM assignments a
    LEFT JOIN delivered d
      ON a.customer_id = d.customer_id
     AND d.since_launch = TRUE
     AND d.hour BETWEEN 0 AND 3
    GROUP BY a.customer_id, a.experiment_group
),
group_summary AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS night_orders,
        AVG(night_orders) AS orders_per_assigned_user,
        COUNT(*) FILTER (WHERE night_orders > 0) AS users_with_orders
    FROM user_orders
    GROUP BY experiment_group
)
SELECT
    *,
    ROUND(
        100.0 * users_with_orders / assigned_users, 2
    ) AS conversion_pct
FROM group_summary
ORDER BY experiment_group;

-- The Welch test, confidence intervals, two-proportion test
-- and weekly experiment trend are calculated in:
-- src/q12_experiment_statistics.py
-- src/weekly_experiment_trend.py
