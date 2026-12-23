
import pandas as pd
import json

# 1. Load data
d = pd.read_csv("data/processed/delivered_orders.csv")
d = d[d["since_launch"] == True].copy()

stores = pd.read_csv("data/raw/stores.csv")
rider_costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

# 2. Classify night and day orders
d["period"] = d["hour"].between(0, 3).map({
    True: "Night",
    False: "Day"
})

# 3. Calculate revenue and variable contribution
d = d.merge(rider_costs, on="hour", how="left")

d["net_revenue"] = (
    costs["gross_margin_on_goods"] * (d["gmv"] - d["discount"])
    + d["delivery_fee"]
)

d["variable_contribution"] = (
    d["net_revenue"]
    - d["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# 4. Find the last date in the dataset
all_dates = []

for filename in [
    "data/processed/delivered_orders.csv",
    "data/processed/refunds.csv",
    "data/processed/cancelled_orders.csv"
]:
    temp = pd.read_csv(filename)
    if "date" in temp.columns:
        all_dates.extend(temp["date"].dropna().tolist())

all_dates = pd.to_datetime(all_dates)
all_dates = all_dates[
    all_dates >= pd.Timestamp("2026-09-28")
]
last_date = all_dates.max().date()

# 5. Calculate all enabled store-nights
night_stores = stores[stores["night_enabled"] == True]

launch_date = pd.Timestamp("2026-09-28").date()
number_of_nights = (last_date - launch_date).days + 1

total_store_nights = len(night_stores) * number_of_nights

night_store_cost = (
    total_store_nights
    * costs["night_store_cost_per_store_per_night_inr"]
)

# 6. Summarize night and day
result = d.groupby("period").agg(
    Orders=("order_id", "count"),
    Net_Revenue=("net_revenue", "sum"),
    Variable_Contribution=("variable_contribution", "sum")
)

result["Night_Store_Cost"] = 0.0
result.loc["Night", "Night_Store_Cost"] = night_store_cost

result["Total_Contribution"] = (
    result["Variable_Contribution"] - result["Night_Store_Cost"]
)

result["Contribution_Per_Order"] = (
    result["Total_Contribution"] / result["Orders"]
)

# 7. Display results
print("\n===== Q6: CONTRIBUTION MARGIN =====")
print("Last dataset date:", last_date)
print("Night-enabled stores:", len(night_stores))
print("Calendar nights since launch:", number_of_nights)
print("Total store-nights:", total_store_nights)
print("Total night-store cost: ₹", round(night_store_cost, 2))
print("\n", result.round(2).to_string())

# 8. Save results
result.to_csv("data/processed/q6_contribution_margin.csv")
print("\nResult saved successfully!")
