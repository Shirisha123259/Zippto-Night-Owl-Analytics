import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("data/processed/weekly_experiment_trend.csv")
plt.figure(figsize=(10, 5))
plt.plot(
    df["week"],
    df["orders_per_user_lift_pct"],
    marker="o",
    linewidth=2
)
plt.axhline(0, linestyle="--")
plt.title("Weekly Free-Delivery Lift in Night Orders")
plt.xlabel("Week Starting")
plt.ylabel("Lift vs Control (%)")
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("reports/weekly_experiment_lift.png", dpi=300)
plt.show()
print("Chart saved to reports/weekly_experiment_lift.png")
