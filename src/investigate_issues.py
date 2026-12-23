
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

orders = pd.read_csv(RAW_DIR / "orders.csv")

# 1. Duplicate investigation
print("\n--- DUPLICATE INVESTIGATION ---")

duplicate_mask = orders.duplicated(
    subset=["order_id"], keep=False
)

duplicate_rows = orders[duplicate_mask]

print("Rows belonging to duplicate ID groups:",
      len(duplicate_rows))

print("Unique duplicated order IDs:",
      duplicate_rows["order_id"].nunique())

print("Completely identical duplicate rows:",
      orders.duplicated().sum())

print("\nExample duplicate records:")
print(
    duplicate_rows.sort_values("order_id")
    .head(10).to_string(index=False)
)

# 2. Refund investigation
print("\n--- REFUND INVESTIGATION ---")

refunds = orders[orders["status"] == "REFUNDED"]

print("Refund rows:", len(refunds))
print("Negative GMV refund rows:", (refunds["gmv"] < 0).sum())
print("Total refund GMV:", refunds["gmv"].sum())

print("\nRefund examples:")
print(refunds.head(5).to_string(index=False))

# 3. Timestamp investigation
print("\n--- TIMESTAMP INVESTIGATION ---")

timestamps = orders["created_at"].astype(str).str.strip()

utc_mask = timestamps.str.endswith("Z", na=False)

print("Total timestamps:", len(timestamps))
print("UTC timestamps ending in Z:", utc_mask.sum())
print("Timestamps without Z:", (~utc_mask).sum())

print("\nUTC examples:")
print(timestamps[utc_mask].head(5).to_list())

print("\nNon-UTC examples:")
print(timestamps[~utc_mask].head(5).to_list())

# 4. City mapping check
print("\n--- CITY MAPPING ---")

city_mapping = {
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city_clean"] = (
    orders["city"].astype(str).str.strip().str.lower()
    .map(city_mapping)
)

print(orders["city_clean"].value_counts(dropna=False))

print("\nInvestigation completed.")
