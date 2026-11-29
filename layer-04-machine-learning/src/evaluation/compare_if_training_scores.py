
from pathlib import Path

import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODEL_DIR = BASE / "models" / "isolation_forest_day_based"

train = pd.read_csv(DATA / "train_monday_wednesday.csv")
val = pd.read_csv(DATA / "validation_thursday.csv")

model = joblib.load(
    MODEL_DIR / "isolation_forest_day_based.joblib"
)
metadata = joblib.load(MODEL_DIR / "metadata.joblib")

features = metadata["features"]
threshold = metadata["thresholds"]["FPR_5"]

train_benign = train[train["Label"] == 0].copy()
val_benign = val[val["Label"] == 0].copy()

# Scores sur les flux BENIGN d'entraînement
train_benign["IF_Score"] = model.decision_function(
    train_benign[features]
)

# Scores sur les flux BENIGN du jeudi
val_benign["IF_Score"] = model.decision_function(
    val_benign[features]
)

fp = val_benign[val_benign["IF_Score"] < threshold]

print("========== TRAINING VS THURSDAY SCORES ==========")

for name, group in [
    ("TRAIN BENIGN", train_benign),
    ("THURSDAY BENIGN", val_benign),
    ("THURSDAY FALSE POSITIVES", fp),
]:
    print(f"\n{name}: {len(group)}")
    print(
        group["IF_Score"].quantile(
            [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.99]
        ).to_string()
    )

print("\n========== ANOMALY RATE ==========")

for name, group in [
    ("TRAIN BENIGN", train_benign),
    ("THURSDAY BENIGN", val_benign),
]:
    count = (group["IF_Score"] < threshold).sum()
    rate = count / len(group) * 100

    print(f"{name}: {count}/{len(group)} ({rate:.2f}%)")

print("\n========== TRAINING SCORE EXTREMES ==========")

print(
    train_benign.nsmallest(10, "IF_Score")[
        ["Destination Port", "Flow Duration", "Total Fwd Packets",
         "Total Backward Packets", "IF_Score"]
    ].to_string(index=False)
)
