
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original orders
orders = pd.read_csv(RAW_DIR / "orders.csv")

print("RAW DATA SUMMARY")
print("----------------")
print("Original rows:", len(orders))

# 1. Check duplicate order IDs
duplicate_count = orders.duplicated(
    subset=["order_id"], keep="first"
).sum()

print("Duplicate order IDs:", duplicate_count)

# 2. Check test orders
test_count = orders["is_test"].astype(str).str.lower().eq("true").sum()

print("Test orders:", test_count)

# 3. Check city names
print("\nCity names before cleaning:")
print(orders["city"].value_counts(dropna=False))

# 4. Check statuses
print("\nOrder statuses:")
print(orders["status"].value_counts(dropna=False))

# 5. Check timestamp formats
print("\nTimestamp examples:")
print(orders["created_at"].head(10).to_string(index=False))

# 6. Check negative GMV rows
negative_gmv = (orders["gmv"] < 0).sum()

print("\nNegative GMV rows:", negative_gmv)

# Save original inspection copy
orders.to_csv(
    PROCESSED_DIR / "orders_inspection_copy.csv",
    index=False
)

print("\nInspection copy saved successfully!")
