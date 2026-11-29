
from pathlib import Path

import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

data = pd.read_csv(DATA / "validation_thursday.csv")

model_dir = MODELS / "isolation_forest_day_based"
model = joblib.load(
    model_dir / "isolation_forest_day_based.joblib"
)
metadata = joblib.load(model_dir / "metadata.joblib")

features = metadata["features"]
threshold = metadata["thresholds"]["FPR_5"]

benign = data[data["Label"] == 0].copy()

scores = model.decision_function(benign[features])
benign["IF_Score"] = scores
benign["Anomaly"] = scores < threshold

fp = benign[benign["Anomaly"]]
tn = benign[~benign["Anomaly"]]

print("========== BENIGN COMPARISON ==========")
print(f"Anomalies (FP): {len(fp)}")
print(f"Normal (TN): {len(tn)}")

selected = [
    "Destination Port",
    "Flow Duration",
    "Flow IAT Mean",
    "Flow IAT Max",
    "Flow Packets/s",
    "Total Fwd Packets",
    "Total Backward Packets",
    "Flow Bytes/s",
    "Fwd IAT Total",
    "Bwd IAT Total",
]

print("\n========== MEDIAN COMPARISON ==========")

comparison = pd.DataFrame({
    "FP_Median": fp[selected].median(),
    "TN_Median": tn[selected].median(),
    "FP_Mean": fp[selected].mean(),
    "TN_Mean": tn[selected].mean(),
})

print(comparison.to_string())

print("\n========== TOP PORTS ==========")

print("\nFalse positives:")
print(fp["Destination Port"].value_counts().head(10))

print("\nCorrectly classified BENIGN:")
print(tn["Destination Port"].value_counts().head(10))

print("\n========== FLOW DURATION QUANTILES ==========")

for name, group in [("FP", fp), ("TN", tn)]:
    print(f"\n{name}")
    print(
        group["Flow Duration"].quantile(
            [0.25, 0.50, 0.75, 0.90, 0.99]
        )
    )
