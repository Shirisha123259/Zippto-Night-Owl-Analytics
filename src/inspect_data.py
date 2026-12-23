
import pandas as pd
from pathlib import Path

# Find the raw data folder
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

for filename in files:
    print("\n" + "=" * 50)
    print("FILE:", filename)

    file_path = DATA_DIR / filename
    df = pd.read_csv(file_path)

    print("Rows and columns:", df.shape)
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 3 rows:")
    print(df.head(3).to_string(index=False))

    print("\nMissing values:")
    print(df.isnull().sum().to_string())
