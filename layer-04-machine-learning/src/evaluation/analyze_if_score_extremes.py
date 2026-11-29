
from pathlib import Path

import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODEL_DIR = BASE / "models" / "isolation_forest_day_based"

data = pd.read_csv(DATA / "validation_thursday.csv")

model = joblib.load(
    MODEL_DIR / "isolation_forest_day_based.joblib"
)
metadata = joblib.load(MODEL_DIR / "metadata.joblib")

features = metadata["features"]
threshold = metadata["thresholds"]["FPR_5"]

benign = data[data["Label"] == 0].copy()

benign["IF_Score"] = model.decision_function(
    benign[features]
)

benign["Anomaly"] = benign["IF_Score"] < threshold

fp = benign[benign["Anomaly"]].copy()
tn = benign[~benign["Anomaly"]].copy()

print("========== SCORE DISTRIBUTION ==========")

for name, group in [("FP", fp), ("TN", tn)]:
    print(f"\n{name}: {len(group)}")
    print(
        group["IF_Score"].quantile(
            [0, 0.01, 0.10, 0.25, 0.50, 0.75, 1]
        ).to_string()
    )

print("\n========== MOST ANOMALOUS BENIGN FLOWS ==========")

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
    "IF_Score",
]

print(
    fp.nsmallest(10, "IF_Score")[selected].to_string(
        index=False
    )
)

print("\n========== FP SCORE GROUPS ==========")

fp["Score_Group"] = pd.cut(
    fp["IF_Score"],
    bins=[-float("inf"), -0.15, -0.10, threshold],
    labels=["Very anomalous", "Anomalous", "Near threshold"],
)

print(fp["Score_Group"].value_counts())
