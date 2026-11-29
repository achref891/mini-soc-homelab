
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"
REPORTS = BASE / "reports"

# Load reference model and Friday dataset
model_data = joblib.load(MODELS / "random_forest.joblib")
model = model_data["model"]
features = model_data["features"]

test = pd.read_csv(DATA / "test_friday.csv")

# Isolate PortScan traffic
portscan = test[test["Attack_Type"] == "PortScan"].copy()

X = portscan[features]
y_pred = model.predict(X)
probabilities = model.predict_proba(X)[:, 1]

portscan["Prediction"] = y_pred
portscan["Attack_Probability"] = probabilities

tp = portscan[portscan["Prediction"] == 1]
fn = portscan[portscan["Prediction"] == 0]

print("========== PORTSCAN ERROR ANALYSIS ==========")
print(f"Total: {len(portscan)}")
print(f"Detected: {len(tp)}")
print(f"Missed: {len(fn)}")

print("\n========== PREDICTION PROBABILITIES ==========")
print("Detected TP:")
print(tp["Attack_Probability"].describe())

print("\nMissed FN:")
print(fn["Attack_Probability"].describe())

# Compare every feature
rows = []

for feature in features:
    tp_values = tp[feature]
    fn_values = fn[feature]

    tp_mean = tp_values.mean()
    fn_mean = fn_values.mean()

    pooled_std = np.sqrt(
        (tp_values.var() + fn_values.var()) / 2
    )

    effect_size = (
        (fn_mean - tp_mean) / pooled_std
        if pooled_std > 0 else 0
    )

    rows.append({
        "Feature": feature,
        "TP_Median": tp_values.median(),
        "FN_Median": fn_values.median(),
        "TP_Mean": tp_mean,
        "FN_Mean": fn_mean,
        "Effect_Size": effect_size,
        "Absolute_Effect": abs(effect_size),
    })

comparison = pd.DataFrame(rows)

comparison = comparison.sort_values(
    "Absolute_Effect",
    ascending=False
)

print("\n========== TOP 20 FEATURE DIFFERENCES ==========")
print(
    comparison.head(20).to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    )
)

REPORTS.mkdir(parents=True, exist_ok=True)

output = REPORTS / "portscan_error_analysis.csv"
comparison.to_csv(output, index=False)

print(f"\nReport saved: {output}")
