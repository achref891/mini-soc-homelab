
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

saved = joblib.load(MODEL_PATH)
model = saved["model"]
features = saved["features"]

df = pd.read_csv(DATA / "test_friday.csv")

probabilities = model.predict_proba(
    df[features]
)[:, 1]

df["Prediction"] = (
    probabilities >= THRESHOLD
).astype(int)

df["Attack_Probability"] = probabilities

print("\n========== TP vs FN FEATURE COMPARISON ==========")

selected_features = [
    "Destination Port",
    "Flow Duration",
    "Flow IAT Mean",
    "Flow IAT Max",
    "Fwd IAT Max",
    "Min Packet Length",
    "Bwd Packet Length Mean",
    "Flow Packets/s",
    "Init_Win_bytes_forward",
    "Total Fwd Packets",
    "Total Backward Packets",
]

for attack in ["Bot", "DDoS", "PortScan"]:
    group = df[df["Attack_Type"] == attack]

    tp = group[group["Prediction"] == 1]
    fn = group[group["Prediction"] == 0]

    print(f"\n========== {attack} ==========")
    print(f"TP: {len(tp)} | FN: {len(fn)}")

    if len(tp) == 0:
        print("No true positives: comparison unavailable.")
        print("\nFalse negative medians:")
        print(fn[selected_features].median().round(3))
        continue

    comparison = pd.DataFrame({
        "TP_Median": tp[selected_features].median(),
        "FN_Median": fn[selected_features].median(),
    })

    print(comparison.round(3))
