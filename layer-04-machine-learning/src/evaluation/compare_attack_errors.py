
from pathlib import Path
import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

train = pd.read_csv(DATA / "train_independent.csv")
test = pd.read_csv(DATA / "test_friday.csv")

model_data = joblib.load(
    MODELS / "random_forest.joblib"
)

model = model_data["model"]
features = model_data["features"]

test["Prediction"] = model.predict(test[features])

attack_types = ["Bot", "DDoS", "PortScan"]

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
]

for attack in attack_types:
    subset = test[test["Attack_Type"] == attack]

    tp = subset[subset["Prediction"] == 1]
    fn = subset[subset["Prediction"] == 0]

    print(f"\n========== {attack} ==========")
    print(f"True Positives: {len(tp)}")
    print(f"False Negatives: {len(fn)}")

    comparison = pd.DataFrame({
        "Detected_TP": tp[selected_features].median(),
        "Missed_FN": fn[selected_features].median(),
    })

    comparison["Difference"] = (
        comparison["Missed_FN"] -
        comparison["Detected_TP"]
    )

    print("\nMedian comparison:")
    print(comparison.to_string())
