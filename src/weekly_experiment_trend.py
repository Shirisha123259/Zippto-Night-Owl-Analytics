import pandas as pd
orders = pd.read_csv("data/processed/delivered_orders.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")
orders["created_at"] = pd.to_datetime(orders["created_at"])
assignments["assigned_at"] = pd.to_datetime(assignments["assigned_at"])
# Keep night orders placed after assignment
orders = orders[
    (orders["created_at"] >= pd.Timestamp("2026-09-28")) &
    (orders["created_at"].dt.hour < 4)
].copy()
# Attach experiment groups
data = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)
# Week beginning Monday
data["week"] = (
    data["created_at"].dt.to_period("W-SUN").apply(lambda p: p.start_time)
)
# Count orders and unique ordering users per group and week
weekly = data.groupby(
    ["week", "experiment_group"]
).agg(
    night_orders=("order_id", "count"),
    users_with_orders=("customer_id", "nunique")
).reset_index()
# Include all assigned users in each week's denominator
assigned = assignments.groupby("experiment_group")["customer_id"].nunique()
weekly["assigned_users"] = weekly["experiment_group"].map(assigned)
weekly["orders_per_assigned_user"] = (
    weekly["night_orders"] / weekly["assigned_users"]
)
weekly["conversion_pct"] = (
    weekly["users_with_orders"] / weekly["assigned_users"] * 100
)
result = weekly.pivot(
    index="week",
    columns="experiment_group",
    values=["night_orders", "orders_per_assigned_user", "conversion_pct"]
)
result.columns = ["_".join(col) for col in result.columns]
result = result.reset_index()
result["orders_per_user_lift_pct"] = (
    (result["orders_per_assigned_user_free_delivery"] /
     result["orders_per_assigned_user_control"] - 1) * 100
)
print("\n===== WEEKLY EXPERIMENT TREND =====")
print(result.round(3).to_string(index=False))
result.to_csv("data/processed/weekly_experiment_trend.csv", index=False)
print("\nSaved: data/processed/weekly_experiment_trend.csv")

