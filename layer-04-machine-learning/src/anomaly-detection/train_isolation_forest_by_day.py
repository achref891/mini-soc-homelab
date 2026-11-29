
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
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
MODELS = BASE / "models"

RANDOM_STATE = 42
RF_THRESHOLD = 0.10
TARGET_FPRS = [0.01, 0.05]

print("Loading Monday-Wednesday training data...")

train = pd.read_csv(DATA / "train_monday_wednesday.csv")
validation = pd.read_csv(DATA / "validation_thursday.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [col for col in train.columns if col not in metadata]

assert features == [
    col for col in validation.columns if col not in metadata
], "Feature mismatch between training and validation!"

# Use BENIGN traffic only
benign = train.loc[
    train["Label"] == 0, features
].copy()

# Remove duplicate feature vectors before splitting
before = len(benign)
benign = benign.drop_duplicates().reset_index(drop=True)

print(f"BENIGN rows before deduplication: {before:,}")
print(f"BENIGN rows after deduplication:  {len(benign):,}")
print(f"Duplicates removed: {before - len(benign):,}")

# Separate fitting and calibration data
X_fit, X_calibration = train_test_split(
    benign,
    test_size=0.20,
    random_state=RANDOM_STATE,
)

print(f"BENIGN fitting samples: {len(X_fit):,}")
print(f"BENIGN calibration samples: {len(X_calibration):,}")
print(f"Features: {len(features)}")

# Train Isolation Forest
model = IsolationForest(
    n_estimators=200,
    contamination="auto",
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

print("\nTraining Isolation Forest...")
model.fit(X_fit)

# Calibrate thresholds using BENIGN training data only
calibration_scores = model.decision_function(X_calibration)

thresholds = {
    f"FPR_{int(fpr * 100)}": float(
        np.quantile(calibration_scores, fpr)
    )
    for fpr in TARGET_FPRS
}

print("\n========== CALIBRATION ==========")

for name, threshold in thresholds.items():
    actual_fpr = float(
        (calibration_scores < threshold).mean()
    )
    print(
        f"{name}: threshold={threshold:.6f}, "
        f"calibration FPR={actual_fpr:.2%}"
    )

# Load Thursday validation
X_val = validation[features]
y_val = validation["Label"].to_numpy()

# Load Day-Based Random Forest
rf_saved = joblib.load(
    MODELS / "random_forest_by_day" /
    "random_forest_by_day.joblib"
)

rf_model = rf_saved["model"]

assert rf_saved["features"] == features, (
    "Random Forest feature mismatch!"
)

rf_probabilities = rf_model.predict_proba(X_val)[:, 1]
rf_predictions = (
    rf_probabilities >= RF_THRESHOLD
).astype("int8")

# Evaluate Isolation Forest and Hybrid OR
results = []

def evaluate(name, predictions):
    tn, fp, fn, tp = confusion_matrix(
        y_val, predictions, labels=[0, 1]
    ).ravel()

    metrics = {
        "Model": name,
        "Accuracy": accuracy_score(y_val, predictions),
        "Precision": precision_score(
            y_val, predictions, zero_division=0
        ),
        "Recall": recall_score(
            y_val, predictions, zero_division=0
        ),
        "F1": f1_score(
            y_val, predictions, zero_division=0
        ),
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
    }

    results.append(metrics)

    print(f"\n========== {name} ==========")
    for key, value in metrics.items():
        if key != "Model":
            print(f"{key}: {value:.4f}" if isinstance(
                value, float
            ) else f"{key}: {value}")

    attacks = validation[validation["Label"] == 1].copy()
    attacks["Prediction"] = predictions[
        validation["Label"].to_numpy() == 1
    ]

    print("\nDetection by attack type:")
    for attack, group in attacks.groupby("Attack_Type"):
        detected = int((group["Prediction"] == 1).sum())
        print(
            f"{attack}: {detected}/{len(group)} "
            f"({detected / len(group):.2%})"
        )


print("\n========== THURSDAY VALIDATION ==========")

evaluate("Day-Based RF", rf_predictions)

for name, threshold in thresholds.items():
    anomaly_scores = model.decision_function(X_val)

    if_predictions = (
        anomaly_scores < threshold
    ).astype("int8")

    evaluate(f"Isolation Forest {name}", if_predictions)

    hybrid_predictions = (
        (rf_predictions == 1) |
        (if_predictions == 1)
    ).astype("int8")

    evaluate(f"Hybrid OR {name}", hybrid_predictions)

# Save new model and calibration metadata
output_dir = MODELS / "isolation_forest_day_based"
output_dir.mkdir(parents=True, exist_ok=True)

joblib.dump(
    model,
    output_dir / "isolation_forest_day_based.joblib"
)

metadata_output = {
    "model": "IsolationForest",
    "training_data": "BENIGN Monday-Wednesday",
    "calibration_data": "BENIGN Monday-Wednesday (20%)",
    "validation_data": "Thursday",
    "features": features,
    "random_state": RANDOM_STATE,
    "n_estimators": 200,
    "thresholds": thresholds,
}

joblib.dump(
    metadata_output,
    output_dir / "metadata.joblib"
)

report = pd.DataFrame(results)
report.to_csv(
    BASE / "reports" / "isolation_forest_day_based_thursday.csv",
    index=False,
)

print("\nModel and metadata saved.")
print("Thursday results saved.")
