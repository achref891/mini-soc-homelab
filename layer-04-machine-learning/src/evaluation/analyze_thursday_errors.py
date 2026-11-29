
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"
REPORTS = BASE / "reports"

THRESHOLD = 0.10

# Load Day-Based Random Forest
saved = joblib.load(
    MODELS / "random_forest_by_day" / "random_forest_by_day.joblib"
)

model = saved["model"]
features = saved["features"]

# Load Thursday validation only
data = pd.read_csv(DATA / "validation_thursday.csv")

X = data[features]
y = data["Label"].to_numpy()

probabilities = model.predict_proba(X)[:, 1]
predictions = (probabilities >= THRESHOLD).astype(int)

data["Prediction"] = predictions
data["Attack_Probability"] = probabilities

tn, fp, fn, tp = confusion_matrix(
    y, predictions, labels=[0, 1]
).ravel()

print("========== THURSDAY ERROR ANALYSIS ==========")
print(f"Threshold: {THRESHOLD}")
print(f"TN={tn} FP={fp} FN={fn} TP={tp}")

print("\n========== FALSE NEGATIVES BY ATTACK TYPE ==========")

attacks = data[data["Label"] == 1]

for attack, group in attacks.groupby("Attack_Type"):
    missed = group[group["Prediction"] == 0]
    detected = group[group["Prediction"] == 1]

    print(
        f"{attack}: "
        f"{len(missed)}/{len(group)} missed "
        f"({len(missed) / len(group) * 100:.2f}%)"
    )

print("\n========== FEATURE COMPARISON ==========")

tp_data = data[data["Label"] == 1]
tp_data = tp_data[tp_data["Prediction"] == 1]

fn_data = data[data["Label"] == 1]
fn_data = fn_data[fn_data["Prediction"] == 0]

rows = []

for feature in features:
    tp_values = tp_data[feature]
    fn_values = fn_data[feature]

    pooled_std = np.sqrt(
        (tp_values.var() + fn_values.var()) / 2
    )

    effect_size = (
        (fn_values.mean() - tp_values.mean()) / pooled_std
        if pooled_std > 0 else 0
    )

    rows.append({
        "Feature": feature,
        "TP_Median": tp_values.median(),
        "FN_Median": fn_values.median(),
        "TP_Mean": tp_values.mean(),
        "FN_Mean": fn_values.mean(),
        "Effect_Size": effect_size,
        "Absolute_Effect": abs(effect_size),
    })

comparison = pd.DataFrame(rows).sort_values(
    "Absolute_Effect", ascending=False
)

print(comparison.head(20).to_string(
    index=False,
    float_format=lambda x: f"{x:.4f}"
))

REPORTS.mkdir(parents=True, exist_ok=True)

output = REPORTS / "thursday_error_analysis.csv"
comparison.to_csv(output, index=False)

print(f"\nReport saved: {output}")
