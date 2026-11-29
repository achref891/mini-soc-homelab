
from pathlib import Path

import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

train = pd.read_csv(DATA / "train_monday_wednesday.csv")
val = pd.read_csv(DATA / "validation_thursday.csv")

train = train[train["Label"] == 0]
val = val[val["Label"] == 0]

features = [
    "Flow Duration",
    "Flow IAT Mean",
    "Flow IAT Max",
    "Fwd IAT Total",
    "Bwd IAT Total",
    "Total Fwd Packets",
    "Total Backward Packets",
]

print("========== BENIGN DISTRIBUTION SHIFT ==========")
print(f"Training BENIGN: {len(train)}")
print(f"Thursday BENIGN: {len(val)}")

for feature in features:
    print(f"\n========== {feature} ==========")

    for name, data in [
        ("TRAIN", train),
        ("THURSDAY", val),
    ]:
        values = data[feature]

        print(f"\n{name}")
        print(
            values.quantile(
                [0.50, 0.75, 0.90, 0.95, 0.99]
            ).to_string()
        )

    print("\nLong-flow proportions:")
    for limit in [10_000_000, 60_000_000, 100_000_000]:
        train_pct = (
            (train[feature] > limit).mean() * 100
        )
        val_pct = (
            (val[feature] > limit).mean() * 100
        )

        print(
            f"> {limit:,}: "
            f"TRAIN={train_pct:.2f}% | "
            f"THURSDAY={val_pct:.2f}%"
        )
