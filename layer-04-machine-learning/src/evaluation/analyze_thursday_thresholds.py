
from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import confusion_matrix

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODEL_PATH = (
    BASE / "models" / "random_forest_by_day"
    / "random_forest_by_day.joblib"
)

model_data = joblib.load(MODEL_PATH)
model = model_data["model"]
features = model_data["features"]

validation = pd.read_csv(
    DATA / "validation_thursday.csv"
)

X = validation[features]
y = validation["Label"].to_numpy()

probabilities = model.predict_proba(X)[:, 1]

validation = validation.copy()
validation["Attack_Probability"] = probabilities

print("========== PROBABILITY DISTRIBUTION ==========")

for attack, group in validation.groupby("Attack_Type"):
    print(f"\n{attack}")
    print(group["Attack_Probability"].describe().to_string())

print("\n========== THRESHOLD EXPERIMENT ==========")

for threshold in [0.10, 0.20, 0.30, 0.40, 0.50]:
    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y, predictions, labels=[0, 1]
    ).ravel()

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    fpr = fp / (fp + tn) if fp + tn else 0

    print(
        f"\nThreshold: {threshold:.2f}"
        f"\nPrecision: {precision:.4f}"
        f"\nRecall:    {recall:.4f}"
        f"\nFPR:       {fpr:.4f}"
        f"\nTP={tp} FP={fp} FN={fn} TN={tn}"
    )

print("\n========== DETECTION BY ATTACK TYPE ==========")

for threshold in [0.10, 0.20, 0.30, 0.40, 0.50]:
    print(f"\nThreshold: {threshold:.2f}")

    for attack, group in validation[
        validation["Label"] == 1
    ].groupby("Attack_Type"):

        detected = (
            group["Attack_Probability"] >= threshold
        ).sum()

        print(
            f"{attack}: {detected}/{len(group)} "
            f"({detected / len(group):.2%})"
        )
