
from pathlib import Path
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

train = pd.read_csv(DATA / "train_independent.csv")
test = pd.read_csv(DATA / "test_friday.csv")

features = [
    "Destination Port",
    "Min Packet Length",
    "Fwd IAT Max",
    "Fwd IAT Total",
    "Flow Duration",
    "Flow IAT Max",
    "Fwd IAT Mean",
    "Init_Win_bytes_forward",
    "Bwd Packet Length Min",
    "Fwd Header Length",
    "Flow IAT Mean",
    "min_seg_size_forward",
    "Init_Win_bytes_backward",
    "Flow Packets/s",
    "Fwd Packets/s",
    "Bwd Packet Length Mean",
    "Fwd Packet Length Min",
    "Bwd Packet Length Std",
    "Fwd Packet Length Max",
    "Flow IAT Std",
]

groups = {
    "Train Monday-Thursday": train,
    "Friday BENIGN": test[test["Label"] == 0],
    "Friday Bot": test[test["Attack_Type"] == "Bot"],
    "Friday DDoS": test[test["Attack_Type"] == "DDoS"],
    "Friday PortScan": test[test["Attack_Type"] == "PortScan"],
}

print("========== FEATURE DISTRIBUTION ANALYSIS ==========")

for feature in features:
    print(f"\n--- {feature} ---")

    for name, df in groups.items():
        values = pd.to_numeric(
            df[feature], errors="coerce"
        ).replace([float("inf"), float("-inf")], pd.NA).dropna()

        if values.empty:
            continue

        print(
            f"{name:25} "
            f"mean={values.mean():.4f} | "
            f"median={values.median():.4f} | "
            f"std={values.std():.4f}"
        )
