import pandas as pd

# Load cleaned data
delivered = pd.read_csv("data/processed/delivered_orders.csv")
refunds = pd.read_csv("data/processed/refunds.csv")

# Keep only records since launch
delivered = delivered[delivered["since_launch"] == True]
refunds = refunds[refunds["since_launch"] == True]

# Calculate delivered GMV by city
delivered_gmv = delivered.groupby("city")["gmv"].sum()

# Calculate refund GMV by city
refund_gmv = refunds.groupby("city")["gmv"].sum()

# Combine both
result = pd.DataFrame({
    "Delivered_GMV": delivered_gmv,
    "Refund_GMV": refund_gmv
}).fillna(0)

result["Net_GMV"] = (
    result["Delivered_GMV"] + result["Refund_GMV"]
)

result = result.sort_values("Net_GMV", ascending=False)

print("\n===== Q2: NET GMV BY CITY =====")
print(result.round(2).to_string())

# Save result
result.to_csv("data/processed/q2_net_gmv_by_city.csv")

print("\nResult saved successfully!")