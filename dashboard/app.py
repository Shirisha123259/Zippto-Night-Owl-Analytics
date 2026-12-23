
import streamlit as st
import pandas as pd
import plotly.express as px
import json
from pathlib import Path

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data" / "processed"

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl Analytics")
st.caption("Night-time business performance | 00:00–04:00 IST")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    delivered = pd.read_csv(DATA / "delivered_orders.csv")
    refunds = pd.read_csv(DATA / "refunds.csv")
    weekly = pd.read_csv(DATA / "weekly_experiment_trend.csv")
    stores = pd.read_csv(RAW / "stores.csv")
    rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")

    with open(RAW / "cost_sheet.json", encoding="utf-8") as f:
        costs = json.load(f)

    with open(DATA / "cleaning_summary.json", encoding="utf-8") as f:
        summary = json.load(f)

    delivered["created_at"] = pd.to_datetime(delivered["created_at"])
    refunds["created_at"] = pd.to_datetime(refunds["created_at"])
    weekly["week"] = pd.to_datetime(weekly["week"])

    return delivered, refunds, weekly, stores, rider_costs, costs, summary


orders, refunds, weekly, stores, rider_costs, costs, summary = load_data()

# --------------------------------------------------
# LAUNCH PERIOD
# --------------------------------------------------

launch = orders[orders["since_launch"].astype(bool)].copy()
launch_refunds = refunds[refunds["since_launch"].astype(bool)].copy()

launch["period"] = launch["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

cities = sorted(launch["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select cities",
    cities,
    default=cities
)

filtered = launch[launch["city"].isin(selected_cities)].copy()

filtered_refunds = launch_refunds[
    launch_refunds["city"].isin(selected_cities)
].copy()

night = filtered[filtered["hour"].between(0, 3)]
day = filtered[~filtered["hour"].between(0, 3)]

# --------------------------------------------------
# BUSINESS OVERVIEW
# --------------------------------------------------

st.subheader("Business Overview")

net_gmv = filtered["gmv"].sum() + filtered_refunds["gmv"].sum()

night_share = (
    len(night) / len(filtered) * 100
    if len(filtered) else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Delivered Orders (All Weeks)",
    f"{summary['delivered_orders']:,}"
)

c2.metric(
    "Launch Period Orders",
    f"{len(filtered):,}"
)

c3.metric(
    "Night Order Share",
    f"{night_share:.2f}%"
)

c4.metric(
    "Net GMV",
    f"₹{net_gmv:,.0f}"
)

st.divider()

# --------------------------------------------------
# 1. NET GMV BY CITY
# --------------------------------------------------

st.subheader("1. Net GMV by City")

city_delivered = filtered.groupby("city")["gmv"].sum()

city_refunds = filtered_refunds.groupby("city")["gmv"].sum()

city_gmv = pd.DataFrame({
    "Delivered GMV": city_delivered,
    "Refund GMV": city_refunds
}).fillna(0)

city_gmv["Net GMV"] = (
    city_gmv["Delivered GMV"] + city_gmv["Refund GMV"]
)

city_gmv = city_gmv.reset_index()

fig = px.bar(
    city_gmv,
    x="city",
    y="Net GMV",
    color="city",
    text_auto=".2s",
    title="Net GMV by City (₹)"
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# 2. NIGHT VS DAY AOV
# --------------------------------------------------

st.subheader("2. Average Order Value: Night vs Day")

aov = filtered.groupby("period").agg(
    orders=("order_id", "count"),
    total_gmv=("gmv", "sum")
).reset_index()

aov["AOV"] = aov["total_gmv"] / aov["orders"]

fig = px.bar(
    aov,
    x="period",
    y="AOV",
    color="period",
    text_auto=".2f",
    title="Average Order Value (₹)"
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# 3. ON-TIME DELIVERY
# --------------------------------------------------

st.subheader("3. On-Time Delivery Performance")

filtered["on_time"] = (
    filtered["delivered_minutes"].notna()
    & filtered["promised_minutes"].notna()
    & (
        filtered["delivered_minutes"]
        <= filtered["promised_minutes"]
    )
)

ontime = filtered.groupby("period").agg(
    total_orders=("order_id", "count"),
    on_time_orders=("on_time", "sum")
).reset_index()

ontime["on_time_pct"] = (
    ontime["on_time_orders"] / ontime["total_orders"] * 100
)

fig = px.bar(
    ontime,
    x="period",
    y="on_time_pct",
    color="period",
    text_auto=".2f",
    title="On-Time Delivery Rate (%)"
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# 4. CONTRIBUTION MARGIN
# --------------------------------------------------

st.subheader("4. Contribution Margin: Night vs Day")

# Identify the rider cost column
hour_col = next(
    (c for c in rider_costs.columns if c.lower() == "hour"),
    None
)

rider_cost_col = next(
    (
        c for c in rider_costs.columns
        if "cost" in c.lower() and c != hour_col
    ),
    None
)

if hour_col is None or rider_cost_col is None:
    st.error("Could not identify hour and rider cost columns.")
else:
    rider_map = dict(zip(
        rider_costs[hour_col],
        rider_costs[rider_cost_col]
    ))

    packaging_cost = costs["packaging_cost_per_order"]
    gross_margin = costs["gross_margin_on_goods"]

    filtered["rider_cost"] = (
        filtered["hour"].map(rider_map)
    )

    filtered["net_revenue"] = (
        gross_margin * (filtered["gmv"] - filtered["discount"].fillna(0))
        + filtered["delivery_fee"].fillna(0)
    )

    filtered["variable_contribution"] = (
        filtered["net_revenue"]
        - filtered["rider_cost"]
        - packaging_cost
    )

    margin = filtered.groupby("period").agg(
        orders=("order_id", "count"),
        variable_contribution=("variable_contribution", "sum")
    ).reset_index()

    # Night store costs, including zero-order store-nights
    store_id_col = "store_id"

    night_flag_col = next(
        (
            c for c in stores.columns
            if "night" in c.lower()
            and ("enable" in c.lower() or "eligible" in c.lower())
        ),
        None
    )

    if night_flag_col is None:
        st.error(
            "Could not identify the night-enabled store column "
            "in stores.csv. Please check its column names."
        )
    else:
        enabled = stores[
            stores[night_flag_col].astype(str).str.lower().isin(
                ["true", "1", "yes", "y"]
            )
        ]

        enabled = enabled[
            enabled["city"].isin(selected_cities)
        ]

        launch_date = pd.Timestamp("2026-09-28")

        # Use all available cleaned dates to count calendar nights
        last_date = orders["created_at"].max().normalize()

        calendar_nights = max(
            0,
            (last_date - launch_date).days + 1
        )

        night_store_cost = (
            len(enabled)
            * calendar_nights
            * costs["night_store_cost_per_store_per_night_inr"]
        )

        margin["store_cost"] = margin["period"].map({
            "Night": night_store_cost,
            "Day": 0
        }).fillna(0)

        margin["total_contribution"] = (
            margin["variable_contribution"] - margin["store_cost"]
        )

        margin["contribution_per_order"] = (
            margin["total_contribution"] / margin["orders"]
        )

        fig = px.bar(
            margin,
            x="period",
            y="contribution_per_order",
            color="period",
            text_auto=".2f",
            title="Contribution Margin per Delivered Order (₹)"
        )

        fig.add_hline(y=0, line_dash="dash")

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            margin[
                [
                    "period",
                    "orders",
                    "variable_contribution",
                    "store_cost",
                    "total_contribution",
                    "contribution_per_order"
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True
        )

# --------------------------------------------------
# 5. EXPERIMENT ANALYSIS
# --------------------------------------------------

st.subheader("5. Free-Delivery Experiment: Weekly Lift")

fig = px.line(
    weekly,
    x="week",
    y="orders_per_user_lift_pct",
    markers=True,
    title="Weekly Orders per Assigned User Lift (%)"
)

fig.add_hline(y=0, line_dash="dash")

st.plotly_chart(fig, use_container_width=True)

# 6. City-wise Night Contribution Margin
st.subheader("6. City-wise Night Contribution Margin")

city_margin = pd.DataFrame({
    "City": ["Hyderabad", "Gurugram", "Mumbai", "Bengaluru"],
    "Contribution per Order": [-53.96, -52.41, -10.43, -2.68]
})

fig = px.bar(
    city_margin,
    x="City",
    y="Contribution per Order",
    color="Contribution per Order",
    title="Night Contribution Margin per Order by City",
    labels={"Contribution per Order": "₹ per order"}
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(city_margin, use_container_width=True)


# 7. Refund Rate: Night vs Day
st.subheader("7. Refund Rate: Night vs Day")

refund_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Refund Rate (%)": [1.81, 2.72]
})

fig = px.bar(
    refund_data,
    x="Period",
    y="Refund Rate (%)",
    text="Refund Rate (%)",
    title="Refund Rate: Night vs Day"
)

st.plotly_chart(fig, use_container_width=True)
st.dataframe(refund_data, use_container_width=True)

# 8. Night Repeat-Customer Rate
st.subheader("8. Night Repeat-Customer Rate")

repeat_data = pd.DataFrame({
    "Customer Type": ["Repeat Customers", "One-Time Customers"],
    "Customers": [7687, 1281]
})

fig = px.pie(
    repeat_data,
    names="Customer Type",
    values="Customers",
    title="Night Customer Repeat Rate",
    hole=0.4
)

st.plotly_chart(fig, use_container_width=True)

st.metric("Night Repeat-Customer Rate", "85.72%")

# --------------------------------------------------
# 9. DATA QUALITY
# --------------------------------------------------

st.subheader("9. Data Quality and Cleaning")

quality = pd.DataFrame({
    "Metric": [
        "Raw rows",
        "Duplicate rows removed",
        "Test rows removed",
        "Raw UTC timestamp rows",
        "Delivered orders after cleaning"
    ],
    "Value": [
        summary["raw_rows"],
        summary["duplicate_rows_removed"],
        summary["test_rows_removed"],
        summary["raw_utc_timestamp_rows"],
        summary["delivered_orders"]
    ]
})

st.dataframe(
    quality,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Zippto Night Owl Analytics | "
    "Night = 00:00–03:59 IST | "
    "Launch period begins 28 September 2026. "
    "Net GMV includes refund transactions. "
    "Contribution margin includes rider, packaging and night-store costs."
)
