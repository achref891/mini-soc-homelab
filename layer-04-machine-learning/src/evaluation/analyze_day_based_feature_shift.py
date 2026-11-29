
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

df["Attack_Probability"] = model.predict_proba(
    df[features]
)[:, 1]

df["Prediction"] = (
    df["Attack_Probability"] >= THRESHOLD
).astype(int)

selected = [
    "Destination Port",
    "Flow Duration",
    "Flow IAT Mean",
    "Flow IAT Max",
    "Fwd IAT Max",
    "Flow Packets/s",
    "Init_Win_bytes_forward",
    "Total Fwd Packets",
]

for attack in ["Bot", "DDoS", "PortScan"]:
    group = df[df["Attack_Type"] == attack]

    print(f"\n========== {attack} ==========")

    if group.empty:
        continue

    print(
        group.groupby("Prediction")[selected]
        .agg(["count", "median", "mean"])
        .round(3)
        .to_string()
    )
