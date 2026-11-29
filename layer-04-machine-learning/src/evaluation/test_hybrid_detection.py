
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

RANDOM_STATE = 42

# Load datasets
train = pd.read_csv(DATA / "train_threshold.csv")
validation = pd.read_csv(DATA / "validation_threshold.csv")
friday = pd.read_csv(DATA / "test_friday.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [c for c in train.columns if c not in metadata]

# Create a separate fitting and calibration split
fit_df, calibration_df = train_test_split(
    train,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=train["Label"],
)

X_fit = fit_df[features]
y_fit = fit_df["Label"]

# Random Forest
rf = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

rf.fit(X_fit, y_fit)

# Isolation Forest: BENIGN traffic only
X_benign = X_fit[y_fit == 0]

if_model = IsolationForest(
    n_estimators=200,
    contamination="auto",
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

if_model.fit(X_benign)

# Calibrate IF thresholds using separate BENIGN samples
calibration_benign = calibration_df[
    calibration_df["Label"] == 0
][features]

calibration_scores = if_model.decision_function(
    calibration_benign
)

thresholds = {
    "FPR_1": float(np.quantile(calibration_scores, 0.01)),
    "FPR_5": float(np.quantile(calibration_scores, 0.05)),
}

print("========== CALIBRATED IF THRESHOLDS ==========")
print(thresholds)


def evaluate(dataset, dataset_name):
    X = dataset[features]
    y = dataset["Label"].to_numpy()

    rf_probability = rf.predict_proba(X)[:, 1]
    if_scores = if_model.decision_function(X)

    rf_prediction = (rf_probability >= 0.50).astype(int)

    predictions = {
        "Random Forest": rf_prediction,
    }

    for threshold_name, threshold in thresholds.items():
        if_prediction = (if_scores < threshold).astype(int)

        predictions[f"Isolation Forest {threshold_name}"] = (
            if_prediction
        )

        # Hybrid OR: either model detects the attack
        predictions[f"Hybrid OR {threshold_name}"] = (
            (rf_prediction == 1) | (if_prediction == 1)
        ).astype(int)

    print(f"\n========== {dataset_name} ==========")

    for name, prediction in predictions.items():
        tn, fp, fn, tp = confusion_matrix(
            y, prediction, labels=[0, 1]
        ).ravel()

        print(f"\n--- {name} ---")
        print(f"Accuracy:  {accuracy_score(y, prediction):.4f}")
        print(f"Precision: {precision_score(y, prediction, zero_division=0):.4f}")
        print(f"Recall:    {recall_score(y, prediction, zero_division=0):.4f}")
        print(f"F1-score:  {f1_score(y, prediction, zero_division=0):.4f}")
        print(f"TN={tn} FP={fp} FN={fn} TP={tp}")

        if "Attack_Type" in dataset.columns:
            attack_results = dataset[
                dataset["Label"] == 1
            ].copy()

            attack_results["Prediction"] = prediction[
                dataset["Label"].to_numpy() == 1
            ]

            for attack, group in attack_results.groupby("Attack_Type"):
                detected = int((group["Prediction"] == 1).sum())

                print(
                    f"{attack}: {detected}/{len(group)} "
                    f"({detected / len(group):.2%})"
                )


# Validation first, then untouched Friday test
evaluate(validation, "VALIDATION")
evaluate(friday, "FRIDAY FINAL TEST")
