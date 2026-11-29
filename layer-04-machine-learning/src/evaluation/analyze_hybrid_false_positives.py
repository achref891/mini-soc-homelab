
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

THRESHOLD_NAME = "FPR_5"

# Load Thursday only
data = pd.read_csv(DATA / "validation_thursday.csv")

# Load Day-Based Isolation Forest
model_dir = MODELS / "isolation_forest_day_based"

model = joblib.load(
    model_dir / "isolation_forest_day_based.joblib"
)
metadata = joblib.load(model_dir / "metadata.joblib")

features = metadata["features"]
threshold = metadata["thresholds"][THRESHOLD_NAME]

# Identify Isolation Forest anomalies
scores = model.decision_function(data[features])
data["IF_Score"] = scores
data["IF_Anomaly"] = scores < threshold

# Only BENIGN traffic incorrectly flagged as anomalous
fp = data[
    (data["Label"] == 0) &
    (data["IF_Anomaly"])
].copy()

print("========== ISOLATION FOREST FALSE POSITIVES ==========")
print(f"Threshold: {threshold:.6f}")
print(f"False positives: {len(fp)}")

print("\n========== DESTINATION PORTS ==========")
print(fp["Destination Port"].value_counts().head(15))

print("\n========== ANOMALY SCORE ==========")
print(fp["IF_Score"].describe())

print("\n========== TOP FEATURE STATISTICS ==========")

rows = []

for feature in features:
    rows.append({
        "Feature": feature,
        "Median": fp[feature].median(),
        "Mean": fp[feature].mean(),
        "Std": fp[feature].std(),
    })

stats = pd.DataFrame(rows)

print(
    stats.sort_values("Std", ascending=False)
    .head(20)
    .to_string(index=False)
)

output = BASE / "reports" / "hybrid_false_positives_thursday.csv"
output.parent.mkdir(parents=True, exist_ok=True)
fp.to_csv(output, index=False)

print(f"\nReport saved: {output}")
