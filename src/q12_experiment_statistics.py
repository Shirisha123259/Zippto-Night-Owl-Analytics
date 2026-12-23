
import pandas as pd
from scipy import stats
import numpy as np

# Load data
e = pd.read_csv("data/raw/experiment_assignment.csv")
d = pd.read_csv("data/processed/delivered_orders.csv")

# Convert timestamps
e["assigned_at"] = pd.to_datetime(e["assigned_at"])
d["created_at"] = pd.to_datetime(d["created_at"])

# Keep delivered night orders since launch
d = d[
    (d["since_launch"] == True) &
    (d["hour"].between(0, 3))
].copy()

# Attach assignment date to each order
orders = d.merge(
    e[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

# Check for orders before assignment
before_assignment = orders[
    orders["created_at"] < orders["assigned_at"]
]

print("Orders before assignment:", len(before_assignment))

# Count only orders after assignment
orders = orders[
    orders["created_at"] >= orders["assigned_at"]
]

# Count orders for every assigned user, including zero
counts = orders.groupby("customer_id").size().rename("orders")

users = e.merge(
    counts,
    on="customer_id",
    how="left"
)

users["orders"] = users["orders"].fillna(0)

free = users[users["experiment_group"] == "free_delivery"]
control = users[users["experiment_group"] == "control"]

# 1. Orders per assigned user
a = free["orders"].mean()
b = control["orders"].mean()
difference = a - b
lift = (a / b - 1) * 100

# Welch's t-test
test = stats.ttest_ind(
    free["orders"],
    control["orders"],
    equal_var=False
)

# 95% confidence interval for mean difference
v1 = free["orders"].var()
v2 = control["orders"].var()
n1 = len(free)
n2 = len(control)

se = np.sqrt(v1 / n1 + v2 / n2)

df = (v1 / n1 + v2 / n2) ** 2 / (
    (v1 / n1) ** 2 / (n1 - 1)
    + (v2 / n2) ** 2 / (n2 - 1)
)

critical = stats.t.ppf(0.975, df)

print("\n===== ORDERS PER ASSIGNED USER =====")
print("Free delivery:", round(a, 4))
print("Control:", round(b, 4))
print("Absolute difference:", round(difference, 4))
print("Relative lift:", round(lift, 2), "%")
print("95% CI:", (
    round(difference - critical * se, 4),
    round(difference + critical * se, 4)
))
print("Welch p-value:", test.pvalue)

# 2. Conversion rate
free_converted = (free["orders"] > 0).sum()
control_converted = (control["orders"] > 0).sum()

p1 = free_converted / n1
p2 = control_converted / n2

pooled = (free_converted + control_converted) / (n1 + n2)

z = (p1 - p2) / np.sqrt(
    pooled * (1 - pooled) * (1 / n1 + 1 / n2)
)

p_value = 2 * stats.norm.sf(abs(z))

se_conversion = np.sqrt(
    p1 * (1 - p1) / n1 +
    p2 * (1 - p2) / n2
)

print("\n===== CONVERSION RATE =====")
print("Free delivery:", round(p1 * 100, 2), "%")
print("Control:", round(p2 * 100, 2), "%")
print("Difference:", round((p1 - p2) * 100, 2), "percentage points")
print("95% CI (percentage points):", (
    round((p1 - p2 - 1.96 * se_conversion) * 100, 2),
    round((p1 - p2 + 1.96 * se_conversion) * 100, 2)
))
print("Two-proportion z-test p-value:", p_value)
