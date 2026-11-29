
from pathlib import Path
import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"
REPORTS = BASE / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

test = pd.read_csv(DATA / "test_friday.csv")

model_data = joblib.load(MODELS / "random_forest.joblib")
model = model_data["model"]
features = model_data["features"]

attack_index = list(model.classes_).index(1)

probabilities = model.predict_proba(test[features])[:, attack_index]

results = test[["Label", "Attack_Type"]].copy()
results["Attack_Probability"] = probabilities
results["Prediction"] = (probabilities >= 0.5).astype(int)

# Save detailed results
output = REPORTS / "prediction_probabilities_friday.csv"
results.to_csv(output, index=False)

print("========== PROBABILITY ANALYSIS ==========")

for attack in ["Bot", "DDoS", "PortScan"]:
    subset = results[results["Attack_Type"] == attack]

    detected = subset[subset["Prediction"] == 1]
    missed = subset[subset["Prediction"] == 0]

    print(f"\n========== {attack} ==========")
    print("Total:", len(subset))
    print("Detected:", len(detected))
    print("Missed:", len(missed))

    print("\nAll attack probability statistics:")
    print(subset["Attack_Probability"].describe())

    print("\nDetected probability statistics:")
    print(detected["Attack_Probability"].describe())

    print("\nMissed probability statistics:")
    print(missed["Attack_Probability"].describe())

    print("\nProbability distribution of missed attacks:")
    bins = pd.cut(
        missed["Attack_Probability"],
        bins=[0, 0.01, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50],
        include_lowest=True,
    )

    print(bins.value_counts().sort_index())

print(f"\nReport saved: {output}")
