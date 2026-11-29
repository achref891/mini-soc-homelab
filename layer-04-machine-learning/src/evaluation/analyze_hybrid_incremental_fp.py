
from pathlib import Path

import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

data = pd.read_csv(DATA / "validation_thursday.csv")

rf_data = joblib.load(
    MODELS / "random_forest_by_day" /
    "random_forest_by_day.joblib"
)

iforest_dir = MODELS / "isolation_forest_day_based"

if_model = joblib.load(
    iforest_dir / "isolation_forest_day_based.joblib"
)
metadata = joblib.load(iforest_dir / "metadata.joblib")

features = metadata["features"]
threshold = metadata["thresholds"]["FPR_5"]

X = data[features]

rf_model = rf_data["model"]
rf_threshold = 0.10

rf_scores = rf_model.predict_proba(X)[:, 1]
rf_pred = rf_scores >= rf_threshold

if_scores = if_model.decision_function(X)
if_pred = if_scores < threshold

data["RF_Prediction"] = rf_pred
data["IF_Prediction"] = if_pred

benign = data[data["Label"] == 0]

rf_fp = benign[benign["RF_Prediction"]]
if_fp = benign[benign["IF_Prediction"]]

incremental = benign[
    (~benign["RF_Prediction"]) &
    (benign["IF_Prediction"])
]

print("========== FALSE POSITIVE COMPARISON ==========")
print(f"RF false positives: {len(rf_fp)}")
print(f"IF false positives: {len(if_fp)}")
print(f"Hybrid false positives: {len(rf_fp) + len(incremental)}")
print(f"IF incremental false positives: {len(incremental)}")

print("\n========== INCREMENTAL FP PORTS ==========")
print(
    incremental["Destination Port"]
    .value_counts()
    .head(15)
    .to_string()
)

print("\n========== INCREMENTAL FP FLOW PROFILE ==========")

selected = [
    "Destination Port",
    "Flow Duration",
    "Flow IAT Mean",
    "Total Fwd Packets",
    "Total Backward Packets",
]

print(incremental[selected].median().to_string())
