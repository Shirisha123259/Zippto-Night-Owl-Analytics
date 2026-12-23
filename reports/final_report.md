# Zippto Night Owl Analytics
## Data Analyst (Gen AI) – AccioJob India AI Open Round 2

**Project:** Night-time business performance analysis  
**Analysis period:** 3 August 2026 – 23 November 2026  
**Launch date:** 28 September 2026  
**Night window:** 00:00–04:00 IST  
**Tools:** Python, Pandas, Plotly, Streamlit, SQL/DuckDB

---

## 1. Executive Summary

This project evaluates Zippto's midnight-to-4 AM grocery delivery operations across Bengaluru, Mumbai, Gurugram and Hyderabad.

The cleaned dataset contains **316,981 delivered orders**. Since the night-service launch, there were **173,726 delivered orders**, of which **16.89%** occurred during the night window.

Night orders had a lower average order value than day orders and a higher on-time delivery rate. However, after accounting for rider costs, packaging costs and night-store operating costs, night operations produced a negative contribution margin of **₹22.78 per order**.

The free-delivery experiment showed a statistically significant increase in orders per assigned user overall, but the weekly lift declined and was nearly zero in the final observed week.

The main business recommendation is to improve night-time unit economics before expanding the service.

## 2. Data Cleaning and Quality (M1)

### Cleaning decisions

- Converted UTC timestamps to IST.
- Treated timestamps without a UTC indicator as IST.
- Standardized city names:
  - Bombay and mumbai → Mumbai
  - bengaluru, Bangalore and BLR → Bengaluru
  - Gurgaon and gurugram → Gurugram
  - hyderabad and Hyd → Hyderabad
- Removed duplicate order IDs, retaining one record per order.
- Removed test orders.
- Separated delivered, refunded and cancelled transactions.
- Kept refunds as separate negative-GMV transactions.
- Restricted delivered-order operating metrics to delivered orders.

### Cleaning results

| Metric | Result |
|---|---:|
| Raw rows | 340,249 |
| Duplicate rows removed | 3,702 |
| Test rows removed | 917 |
| Raw UTC timestamp rows | 102,224 |
| Cleaned delivered orders | 316,981 |
| Refund rows | 10,005 |
| Cancelled orders | 8,661 |
| Standardized cities | 4 |

**Important:** Duplicate and test-row counts can overlap. They should not be added to calculate total removed rows.

All refund records were matched to their original delivered order IDs. There were no unmatched refund records.

## 3. Unit Economics (M2)

### Cost assumptions

- Gross margin on goods: 22%
- Packaging cost: ₹7 per order
- Night store cost: ₹2,300 per night-enabled store per night
- Night-enabled stores: 16
- Calendar nights since launch through 23 November: 57
- Rider cost varies by delivery hour.

### Contribution formula

Net revenue:

`0.22 × (GMV − Discount) + Delivery Fee`

Variable contribution:

`Net Revenue − Rider Cost − Packaging Cost`

Total contribution:

`Variable Contribution − Night Store Cost`

Night-store costs include all eligible store-nights, including nights with zero orders.

### Night vs Day results

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Net revenue | ₹20,067,264.76 | ₹3,336,581.57 |
| Variable contribution | ₹14,030,313.76 | ₹1,429,286.57 |
| Night store cost | ₹0 | ₹2,097,600 |
| Total contribution | ₹14,030,313.76 | −₹668,313.43 |
| Contribution per order | ₹97.17 | −₹22.78 |

**Finding:** Night operations are currently loss-making after allocating night-store costs.

## 4. Twelve Business Questions (M3)

| # | Business question | Answer |
|---|---|---|
| 1 | How many delivered orders remain after cleaning? | 316,981 |
| 2 | What is net GMV by city since launch? | Bengaluru ₹32,119,888.75; Mumbai ₹29,161,024.59; Gurugram ₹17,013,914.02; Hyderabad ₹16,812,980.89 |
| 3 | What share of delivered orders are night orders? | 16.89% |
| 4 | What is night vs day AOV? | Night ₹475.08; Day ₹575.30 |
| 5 | What is night vs day on-time delivery? | Night 80.31%; Day 66.58% |
| 6 | What is contribution margin per order? | Night −₹22.78; Day ₹97.17 |
| 7 | Which city has the most negative night contribution per order? | Hyderabad, −₹53.96 |
| 8 | What is the repeat rate among night customers? | 85.72% |
| 9 | What is the refund rate for night vs day? | Night 2.72%; Day 1.81% |
| 10 | How many duplicate rows were removed? | 3,702 |
| 11 | How many raw timestamp rows were UTC? | 102,224 |
| 12 | What is the free-delivery experiment's orders-per-user lift? | +14.85% |

### Q2 – Net GMV by city

| City | Net GMV |
|---|---:|
| Bengaluru | ₹32,119,888.75 |
| Mumbai | ₹29,161,024.59 |
| Gurugram | ₹17,013,914.02 |
| Hyderabad | ₹16,812,980.89 |

Total net GMV since launch: **₹95,107,808.25**.

### Q8 – Repeat-customer calculation

- Night customers: 8,968
- Repeat night customers: 7,687
- One-time night customers: 1,281
- Repeat rate: 85.72%

This is the repeat rate among customers who placed at least one night order, not the conversion rate among all assigned users.

### Q9 – Refund-rate methodology

Refund amounts are negative GMV transactions. Refunds are linked to the original delivered order to classify the original order as night or day. The refund rate is calculated as the absolute refund GMV divided by delivered GMV for the corresponding period.

| Period | Delivered GMV | Refund GMV | Refund rate |
|---|---:|---:|---:|
| Day | ₹83,063,651.18 | −₹1,503,782.75 | 1.81% |
| Night | ₹13,940,154.26 | −₹378,998.28 | 2.72% |

## 5. Free-Delivery Experiment (M4)

### Experiment setup

- Assigned users: 42,000
- Free-delivery group: 21,098
- Control group: 20,902
- Both groups were assigned at the launch timestamp.
- No observed orders occurred before assignment.
- Outcome: night delivered orders per assigned user.

### Overall results

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Users with night orders | 4,426 | 4,542 |
| Night orders | 13,589 | 15,754 |
| Orders per assigned user | 0.6501 | 0.7467 |
| Conversion rate | 21.1750% | 21.5281% |

Orders-per-assigned-user lift: **+14.85%**.

The estimated absolute difference was +0.0966 orders per assigned user, with a 95% confidence interval of approximately +0.067 to +0.126 and Welch test p-value of approximately 1.66 × 10⁻¹⁰.

The conversion-rate difference was approximately +0.35 percentage points, with a 95% confidence interval of −0.43 to +1.14 percentage points and p-value approximately 0.377.

**Interpretation:** The treatment group generated significantly more night orders per assigned user. However, the conversion-rate difference was not statistically significant. The result should not be described as a proven increase in the number of customers converting.

### Weekly lift and novelty

| Week starting | Orders-per-user lift |
|---|---:|
| 28 Sep | +36.57% |
| 5 Oct | +27.19% |
| 12 Oct | +12.05% |
| 19 Oct | +14.42% |
| 26 Oct | +10.19% |
| 2 Nov | +12.51% |
| 9 Nov | +7.47% |
| 16 Nov | −0.03% |

The treatment lift declined over time and was almost zero in the final observed week. This pattern is consistent with a possible novelty effect, but does not by itself prove novelty caused the decline.

## 6. Dashboard (M5)

The Streamlit dashboard presents:

1. Net GMV by city
2. Average order value: night vs day
3. On-time delivery performance
4. Contribution margin: night vs day
5. Weekly free-delivery experiment lift
6. City-wise night contribution margin
7. Refund rate: night vs day
8. Night repeat-customer rate
9. Data quality and cleaning summary

The dashboard includes city filters and highlights key operating and financial metrics.

## 7. CFO Memo (M6)

### To: Chief Financial Officer, Zippto
### Subject: Night Operations – Profitability and Experiment Review

**Recommendation: Improve unit economics before expanding night operations.**

Night orders represent 16.89% of delivered orders since launch. Night service has an 80.31% on-time delivery rate, higher than the day rate of 66.58%. Night customers also show an 85.72% repeat rate.

However, night AOV is ₹475.08 compared with ₹575.30 during the day. More importantly, night contribution is −₹22.78 per order after rider, packaging and store operating costs. Total night contribution is −₹668,313.43 over the analysis period.

Hyderabad has the weakest city-level night contribution at −₹53.96 per order, followed by Gurugram at −₹52.41. Bengaluru is closest to break-even at −₹2.68.

The free-delivery experiment increased orders per assigned user by 14.85% overall, but weekly lift declined to approximately zero in the final observed week. The experiment therefore provides evidence of increased order frequency during the observed period, but not evidence that the effect is durable or profitable.

**Recommended actions:**

1. Review night staffing and store operating costs, especially in Hyderabad and Gurugram.
2. Test minimum basket values or targeted pricing to improve night contribution.
3. Investigate the higher night refund rate of 2.72%.
4. Avoid broad free-delivery expansion until incremental contribution after delivery costs is measured.
5. Continue monitoring weekly experiment performance and repeat behaviour.

The next decision should be based on incremental contribution margin, not order growth alone.

## 8. AI Judgment and Validation (M7)

AI assistance may be used to accelerate coding, documentation and debugging. All final analytical decisions and outputs must be checked against the source dataset and reproducible scripts.

Validation performed:

- Checked duplicate IDs after cleaning.
- Checked city normalization and missing timestamps.
- Verified refund records against original delivered orders.
- Reconciled contribution calculations with the cost assumptions.
- Checked experiment assignment groups and pre-assignment orders.
- Used statistical tests to distinguish order-frequency evidence from conversion-rate evidence.

AI-generated suggestions are not treated as evidence. Final conclusions are based on calculated results and documented assumptions.

## 9. Reproducibility and Project Files

Key scripts:

- `src/final_cleaning.py`
- `src/q6_contribution_margin.py`
- `src/q7_city_night_margin.py`
- `src/weekly_experiment_trend.py`
- `dashboard/app.py`

Key outputs:

- `data/processed/delivered_orders.csv`
- `data/processed/refunds.csv`
- `data/processed/cancelled_orders.csv`
- `data/processed/cleaning_summary.json`
- `reports/weekly_experiment_lift.png`

Run the dashboard:

`streamlit run dashboard/app.py`

---

**Conclusion:** Zippto's night service demonstrates promising customer engagement and delivery performance, but current night operations are not contribution-positive after store costs. Operational cost optimization and careful experiment monitoring should precede expansion.