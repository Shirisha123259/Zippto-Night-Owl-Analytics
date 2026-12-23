
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
orders = pd.read_csv(BASE_DIR / "data" / "raw" / "orders.csv")

# Find all duplicated order IDs
duplicates = orders[
    orders.duplicated("order_id", keep=False)
].copy()

print("\n1. RECORDS PER DUPLICATE ORDER ID")
print(duplicates.groupby("order_id").size().value_counts().sort_index())

print("\n2. SOURCE SYSTEMS")
print(pd.crosstab(
    duplicates["order_id"],
    duplicates["source_system"]
).value_counts())

print("\n3. DUPLICATE STATUS COMPARISON")
print(pd.crosstab(
    duplicates["source_system"],
    duplicates["status"]
))

print("\n4. TEST ORDER COMPARISON")
print(pd.crosstab(
    duplicates["source_system"],
    duplicates["is_test"]
))

print("\n5. REFUND ORDER ID EXAMPLES")
print(
    orders[orders["status"] == "REFUNDED"]
    [["order_id", "status", "gmv"]]
    .head(10).to_string(index=False)
)

print("\nDuplicate verification completed.")
