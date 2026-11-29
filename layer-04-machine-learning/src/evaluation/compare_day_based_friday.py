
from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

test = pd.read_csv(DATA / "test_friday.csv")

X = test[
    joblib.load(
        MODELS / "random_forest_by_day"
        / "random_forest_by_day.joblib"
    )["features"]
]
y = test["Label"].to_numpy()

# Load original model
original_data = joblib.load(
    MODELS / "random_forest.joblib"
)

# Load day-based model
day_data = joblib.load(
    MODELS / "random_forest_by_day"
    / "random_forest_by_day.joblib"
)

models = [
    ("Original RF - threshold 0.50",
     original_data["model"],
     0.50,
     original_data["features"]),

    ("Day-Based RF - threshold 0.10",
     day_data["model"],
     0.10,
     day_data["features"]),

     (
    "Day-Based RF - threshold 0.20",
    day_data["model"],
    0.20,
    day_data["features"],
     ),
]

for name, model, threshold, features in models:
    probabilities = model.predict_proba(
        test[features]
    )[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y, predictions, labels=[0, 1]
    ).ravel()

    print(f"\n========== {name} ==========")
    print(f"Threshold: {threshold}")
    print(f"Accuracy:  {accuracy_score(y, predictions):.4f}")
    print(f"Precision: {precision_score(y, predictions, zero_division=0):.4f}")
    print(f"Recall:    {recall_score(y, predictions, zero_division=0):.4f}")
    print(f"F1-score:  {f1_score(y, predictions, zero_division=0):.4f}")
    print(f"TN={tn} FP={fp} FN={fn} TP={tp}")

    print("\nDetection by attack type:")

    attack_results = test[
        test["Label"] == 1
    ].copy()

    attack_results["Prediction"] = predictions[
        test["Label"].to_numpy() == 1
    ]

    for attack, group in attack_results.groupby("Attack_Type"):
        detected = int(
            (group["Prediction"] == 1).sum()
        )

        print(
            f"{attack}: {detected}/{len(group)} "
            f"({detected / len(group):.2%})"
        )
