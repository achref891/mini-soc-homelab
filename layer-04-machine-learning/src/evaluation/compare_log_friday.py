
from pathlib import Path

import joblib
import numpy as np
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

THRESHOLD = 0.10

test = pd.read_csv(DATA / "test_friday.csv")
y = test["Label"].to_numpy()

models = [
    (
        "Day-Based RF",
        MODELS / "random_forest_by_day"
        / "random_forest_by_day.joblib",
        False,
    ),
    (
        "Log RF",
        MODELS / "random_forest_log"
        / "random_forest_log.joblib",
        True,
    ),
]

for name, path, use_log in models:
    saved = joblib.load(path)
    model = saved["model"]
    features = saved["features"]

    X = test[features].copy()

    if use_log:
        for feature in saved["log_features"]:
            X[feature] = np.log1p(X[feature].abs())

    probabilities = model.predict_proba(X)[:, 1]
    predictions = (probabilities >= THRESHOLD).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y, predictions, labels=[0, 1]
    ).ravel()

    print(f"\n========== {name} ==========")
    print(f"Threshold: {THRESHOLD}")
    print(f"Accuracy:  {accuracy_score(y, predictions):.4f}")
    print(f"Precision: {precision_score(y, predictions, zero_division=0):.4f}")
    print(f"Recall:    {recall_score(y, predictions, zero_division=0):.4f}")
    print(f"F1-score:  {f1_score(y, predictions, zero_division=0):.4f}")
    print(f"TN={tn} FP={fp} FN={fn} TP={tp}")

    print("\nDetection by attack type:")

    attacks = test[test["Label"] == 1].copy()
    attacks["Prediction"] = predictions[
        test["Label"].to_numpy() == 1
    ]

    for attack, group in attacks.groupby("Attack_Type"):
        detected = int((group["Prediction"] == 1).sum())

        print(
            f"{attack}: {detected}/{len(group)} "
            f"({detected / len(group):.2%})"
        )
