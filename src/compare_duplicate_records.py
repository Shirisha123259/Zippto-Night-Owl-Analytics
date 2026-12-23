
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
orders = pd.read_csv(BASE_DIR / "data" / "raw" / "orders.csv")

# Convert UTC timestamps to IST.
# Timestamps without Z are assumed to already be IST.
def convert_to_ist(value):
    value = str(value).strip()

    if value.endswith("Z"):
        return (
            pd.to_datetime(value, utc=True)
            .tz_convert("Asia/Kolkata")
            .tz_localize(None)
        )

    return pd.to_datetime(value)

orders["created_at_ist"] = orders["created_at"].apply(
    convert_to_ist
)

# Select duplicated order IDs
duplicates = orders[
    orders.duplicated("order_id", keep=False)
].copy()

# Compare transaction fields after timezone conversion
comparison_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "created_at_ist"
]

# Count how many duplicate groups match on all fields
matches = duplicates.groupby("order_id").apply(
    lambda group: group[comparison_columns]
    .nunique(dropna=False)
    .eq(1)
    .all(),
    include_groups=False
)

print("\n--- DUPLICATE COMPARISON RESULTS ---")
print("Duplicate groups:", len(matches))
print("Groups matching after IST conversion:", matches.sum())
print("Groups with differences:", (~matches).sum())

print("\n--- EXAMPLE GROUPS WITH DIFFERENCES ---")

different_ids = matches[~matches].index[:5]

print(
    duplicates[duplicates["order_id"].isin(different_ids)]
    .sort_values("order_id")
    .to_string(index=False)
)

print("\n--- TIMEZONE CONVERSION EXAMPLES ---")
print(
    duplicates[
        ["order_id", "source_system", "created_at",
         "created_at_ist"]
    ].head(10).to_string(index=False)
)

print("\nComparison completed.")
