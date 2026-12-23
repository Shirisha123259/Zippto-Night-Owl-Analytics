
import pandas as pd
from pathlib import Path
import json

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load original data
orders = pd.read_csv(RAW_DIR / "orders.csv")

raw_rows = len(orders)
raw_duplicate_rows = int(orders.duplicated("order_id", keep="first").sum())
raw_test_rows = int(orders["is_test"].sum())
raw_utc_rows = int(
    orders["created_at"].astype(str).str.strip().str.endswith("Z").sum()
)

# Convert timestamps to IST
def convert_to_ist(value):
    value = str(value).strip()

    if value.endswith("Z"):
        return (
            pd.to_datetime(value, utc=True)
            .tz_convert("Asia/Kolkata")
            .tz_localize(None)
        )

    return pd.to_datetime(value)

orders["created_at"] = orders["created_at"].apply(convert_to_ist)

# Standardize city names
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

orders["city"] = (
    orders["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

# Remove verified duplicate order records.
# All duplicate groups were confirmed identical after IST conversion.
orders = orders.drop_duplicates(subset="order_id", keep="first").copy()

# Remove test orders
orders = orders[~orders["is_test"]].copy()

# Separate transaction types
delivered = orders[orders["status"] == "DELIVERED"].copy()
refunds = orders[orders["status"] == "REFUNDED"].copy()
cancelled = orders[orders["status"] == "CANCELLED"].copy()

# Add useful time columns to delivered orders
delivered["hour"] = delivered["created_at"].dt.hour
delivered["date"] = delivered["created_at"].dt.date
delivered["week"] = delivered["created_at"].dt.to_period("W").astype(str)

delivered["period"] = delivered["hour"].apply(
    lambda hour: "night" if 0 <= hour < 4 else "day"
)

delivered["since_launch"] = (
    delivered["created_at"] >= pd.Timestamp("2026-09-28 00:00:00")
)

# Add useful time columns to refunds
refunds["hour"] = refunds["created_at"].dt.hour
refunds["date"] = refunds["created_at"].dt.date
refunds["period"] = refunds["hour"].apply(
    lambda hour: "night" if 0 <= hour < 4 else "day"
)

refunds["since_launch"] = (
    refunds["created_at"] >= pd.Timestamp("2026-09-28 00:00:00")
)

# Save processed files
delivered.to_csv(PROCESSED_DIR / "delivered_orders.csv", index=False)
refunds.to_csv(PROCESSED_DIR / "refunds.csv", index=False)
cancelled.to_csv(PROCESSED_DIR / "cancelled_orders.csv", index=False)

# Save cleaning summary
summary = {
    "raw_rows": raw_rows,
    "duplicate_rows_removed": raw_duplicate_rows,
    "test_rows_removed": raw_test_rows,
    "raw_utc_timestamp_rows": raw_utc_rows,
    "rows_after_deduplication_and_test_removal": len(orders),
    "delivered_orders": len(delivered),
    "refund_rows": len(refunds),
    "cancelled_orders": len(cancelled),
    "city_names_after_standardization": sorted(
        orders["city"].dropna().unique().tolist()
    )
}

with open(PROCESSED_DIR / "cleaning_summary.json", "w") as file:
    json.dump(summary, file, indent=4)

print("\n===== ZIPPTO DATA CLEANING SUMMARY =====")
for key, value in summary.items():
    print(f"{key}: {value}")

print("\nCleaned files saved successfully in data/processed/")
