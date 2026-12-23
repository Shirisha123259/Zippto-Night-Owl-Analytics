import pandas as pd
import json

# Load data
d = pd.read_csv("data/processed/delivered_orders.csv")
d = d[
    (d["since_launch"] == True) &
    (d["hour"].between(0, 3))
].copy()

stores = pd.read_csv("data/raw/stores.csv")
rider = pd.read_csv("data/raw/cost_rider_by_hour.csv")

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

# Calculate contribution before store costs
d = d.merge(rider, on="hour", how="left")

d["contribution"] = (
    0.22 * (d["gmv"] - d["discount"])
    + d["delivery_fee"]
    - d["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# Calculate number of calendar nights
last_date = pd.Timestamp("2026-11-23").date()
launch_date = pd.Timestamp("2026-09-28").date()
nights = (last_date - launch_date).days + 1

# Night-enabled stores per city
enabled = stores[stores["night_enabled"] == True]
store_counts = enabled.groupby("city")["store_id"].count()

# City-level contribution
result = d.groupby("city").agg(
    Night_Orders=("order_id", "count"),
    Variable_Contribution=("contribution", "sum")
)

result["Enabled_Stores"] = store_counts
result["Night_Store_Cost"] = (
    result["Enabled_Stores"]
    * nights
    * costs["night_store_cost_per_store_per_night_inr"]
)

result["Total_Contribution"] = (
    result["Variable_Contribution"]
    - result["Night_Store_Cost"]
)

result["Contribution_Per_Night_Order"] = (
    result["Total_Contribution"] / result["Night_Orders"]
)

result = result.sort_values("Contribution_Per_Night_Order")

print("\n===== Q7: CITY NIGHT CONTRIBUTION =====")
print(result.round(2).to_string())

print("\nMost negative city:")
print(result["Contribution_Per_Night_Order"].idxmin())

result.to_csv("data/processed/q7_city_night_margin.csv")