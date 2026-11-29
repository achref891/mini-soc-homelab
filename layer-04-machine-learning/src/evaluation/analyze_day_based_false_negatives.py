
from pathlib import Path

import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODEL_PATH = (
    BASE / "models" / "random_forest_by_day"
    / "random_forest_by_day.joblib"
)

THRESHOLD = 0.10

# Load model and Friday test dataset
saved = joblib.load(MODEL_PATH)
model = saved["model"]
features = saved["features"]

df = pd.read_csv(DATA / "test_friday.csv")

X = df[features]
y = df["Label"]

# Predict attack probabilities
probabilities = model.predict_proba(X)[:, 1]
predictions = (probabilities >= THRESHOLD).astype(int)

df["Attack_Probability"] = probabilities
df["Prediction"] = predictions

# Keep only false negatives
fn = df[(df["Label"] == 1) & (df["Prediction"] == 0)]

print("\n========== FALSE NEGATIVES ==========")
print(f"Threshold: {THRESHOLD}")
print(f"Total attacks: {(y == 1).sum()}")
print(f"False negatives: {len(fn)}")

print("\n========== FALSE NEGATIVES BY ATTACK TYPE ==========")

for attack, group in fn.groupby("Attack_Type"):
    total = (df["Attack_Type"] == attack).sum()
    print(
        f"{attack}: {len(group)}/{total} "
        f"({len(group) / total:.2%})"
    )

print("\n========== PROBABILITY DISTRIBUTION ==========")

for attack, group in df[df["Label"] == 1].groupby("Attack_Type"):
    scores = group["Attack_Probability"]

    print(f"\n{attack}")
    print(f"Mean:   {scores.mean():.6f}")
    print(f"Median: {scores.median():.6f}")
    print(f"Max:    {scores.max():.6f}")

# Save false negatives
REPORT_DIR = BASE / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

output = REPORT_DIR / "day_based_false_negatives_friday.csv"
fn.to_csv(output, index=False)

print(f"\nFalse negatives saved to: {output}")
