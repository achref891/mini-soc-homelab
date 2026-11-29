
from pathlib import Path

import pandas as pd
from scipy.stats import skew

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

train = pd.read_csv(
    DATA / "train_monday_wednesday.csv"
)

features = [
    "Destination Port",
    "Flow Duration",
    "Flow IAT Mean",
    "Flow IAT Max",
    "Fwd IAT Max",
    "Flow Packets/s",
    "Init_Win_bytes_forward",
]

print("\n========== FEATURE SKEWNESS ==========")

for feature in features:
    values = train[feature].dropna()

    print(
        f"{feature}: "
        f"skewness={skew(values):.4f}, "
        f"min={values.min():.4f}, "
        f"max={values.max():.4f}"
    )
