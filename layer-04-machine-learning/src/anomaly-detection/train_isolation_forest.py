
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split

BASE_DIR = Path("layer-04-machine-learning")
DATA_DIR = BASE_DIR / "datasets" / "processed"
MODEL_DIR = BASE_DIR / "models" / "isolation_forest"

RANDOM_STATE = 42
TARGET_FPRS = [0.01, 0.05]

print("Loading independent datasets...")

train = pd.read_csv(DATA_DIR / "train_independent.csv")
test = pd.read_csv(DATA_DIR / "test_friday.csv")

metadata_columns = ["Label", "Attack_Type", "Source_Day"]
features = [col for col in train.columns if col not in metadata_columns]

X_train = train[features]
y_train = train["Label"]

X_test = test[features]
y_test = test["Label"]

# Keep only BENIGN traffic for training and validation
X_benign = X_train[y_train == 0]

X_fit, X_val = train_test_split(
    X_benign,
    test_size=0.20,
    random_state=RANDOM_STATE,
)

print(f"BENIGN training samples: {len(X_fit):,}")
print(f"BENIGN validation samples: {len(X_val):,}")
print(f"Friday test samples: {len(X_test):,}")
print(f"Features: {len(features)}")

# Train Isolation Forest only on BENIGN training data
model = IsolationForest(
    n_estimators=200,
    contamination="auto",
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

print("\nTraining Isolation Forest...")
model.fit(X_fit)

# Lower decision_function scores indicate more anomalous traffic
validation_scores = model.decision_function(X_val)

# Calibrate thresholds using BENIGN validation data only
thresholds = {
    f"FPR_{int(fpr * 100)}": float(np.quantile(validation_scores, fpr))
    for fpr in TARGET_FPRS
}

print("\n========== CALIBRATED THRESHOLDS ==========")

for name, threshold in thresholds.items():
    validation_fpr = float((validation_scores < threshold).mean())
    print(
        f"{name}: threshold={threshold:.6f}, "
        f"validation FPR={validation_fpr:.2%}"
    )

# Evaluate on the untouched Friday test set
test_scores = model.decision_function(X_test)

for name, threshold in thresholds.items():
    y_pred = (test_scores < threshold).astype("int8")

    print(f"\n========== RESULTS: {name} ==========")
    print(f"Threshold: {threshold:.6f}")
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            y_pred,
            target_names=["BENIGN", "ATTACK"],
            digits=4,
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    print("\nPerformance by attack type:")

    results = test[test["Label"] == 1].copy()
    results["Predicted"] = y_pred[test["Label"].to_numpy() == 1]

    for attack, group in results.groupby("Attack_Type"):
        detected = int((group["Predicted"] == 1).sum())
        print(
            f"{attack}: {detected / len(group):.2%} "
            f"detected ({detected}/{len(group)})"
        )

# Save model and calibration metadata
MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(model, MODEL_DIR / "isolation_forest.joblib")

metadata = {
    "model": "IsolationForest",
    "dataset": "CIC-IDS2017",
    "training_data": "BENIGN Monday-Thursday (80%)",
    "validation_data": "BENIGN Monday-Thursday (20%)",
    "testing_data": "Friday",
    "features": features,
    "random_state": RANDOM_STATE,
    "n_estimators": 200,
    "thresholds": thresholds,
}

joblib.dump(metadata, MODEL_DIR / "metadata.joblib")

print("\nCalibrated model and thresholds saved successfully.")
print(f"Model directory: {MODEL_DIR}")
