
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


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "datasets" / "processed"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

TEST_FILE = DATA_DIR / "test_friday.csv"

RF_FILE = MODEL_DIR / "random_forest_by_day" / "random_forest_by_day.joblib"
IF_FILE = MODEL_DIR / "isolation_forest_day_based" / "isolation_forest_day_based.joblib"
IF_METADATA_FILE = MODEL_DIR / "isolation_forest_day_based" / "metadata.joblib"

RF_THRESHOLD = 0.10


# ============================================================
# LOAD DATA AND MODELS
# ============================================================

print("Loading Friday dataset...")

df = pd.read_csv(TEST_FILE)

y_true = df["Label"].astype(int).to_numpy()

print(f"Friday samples: {len(df)}")
print(f"BENIGN: {(y_true == 0).sum()}")
print(f"ATTACK: {(y_true == 1).sum()}")

print("\nLoading models...")

rf_bundle = joblib.load(RF_FILE)
rf_model = rf_bundle["model"]
rf_features = rf_bundle["features"]

if_model = joblib.load(IF_FILE)
if_metadata = joblib.load(IF_METADATA_FILE)

if_features = if_metadata["features"]
if_thresholds = if_metadata["thresholds"]

if_fpr1_threshold = if_thresholds["FPR_1"]
if_fpr5_threshold = if_thresholds["FPR_5"]

print(f"Random Forest features: {len(rf_features)}")
print(f"Isolation Forest features: {len(if_features)}")
print(f"RF threshold: {RF_THRESHOLD}")
print(f"IF FPR_1 threshold: {if_fpr1_threshold:.6f}")
print(f"IF FPR_5 threshold: {if_fpr5_threshold:.6f}")


# ============================================================
# PREPARE FEATURES
# ============================================================

X_rf = df[rf_features].copy()
X_if = df[if_features].copy()

X_rf = X_rf.replace([np.inf, -np.inf], np.nan)
X_if = X_if.replace([np.inf, -np.inf], np.nan)

if X_rf.isna().any().any() or X_if.isna().any().any():
    raise ValueError("Missing or infinite feature values found in Friday dataset.")

print("\nFeature preparation completed.")


# ============================================================
# RANDOM FOREST PREDICTIONS
# ============================================================

print("\nRunning Random Forest...")

rf_probabilities = rf_model.predict_proba(X_rf)[:, 1]
rf_predictions = (rf_probabilities >= RF_THRESHOLD).astype(int)


# ============================================================
# ISOLATION FOREST PREDICTIONS
# ============================================================

print("Running Isolation Forest...")

if_scores = if_model.decision_function(X_if)

if_predictions_fpr1 = (
    if_scores < if_fpr1_threshold
).astype(int)

if_predictions_fpr5 = (
    if_scores < if_fpr5_threshold
).astype(int)


# ============================================================
# HYBRID PREDICTIONS (RANDOM FOREST OR ISOLATION FOREST)
# ============================================================

hybrid_fpr1_predictions = np.logical_or(
    rf_predictions,
    if_predictions_fpr1
).astype(int)

hybrid_fpr5_predictions = np.logical_or(
    rf_predictions,
    if_predictions_fpr5
).astype(int)


# ============================================================
# EVALUATION FUNCTION
# ============================================================

def evaluate_model(name, predictions):

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        predictions,
        labels=[0, 1]
    ).ravel()

    return {
        "Model": name,
        "Accuracy": accuracy_score(y_true, predictions),
        "Precision": precision_score(
            y_true, predictions, zero_division=0
        ),
        "Recall": recall_score(
            y_true, predictions, zero_division=0
        ),
        "F1": f1_score(
            y_true, predictions, zero_division=0
        ),
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
    }


# ============================================================
# OVERALL RESULTS
# ============================================================

predictions_by_model = {
    "Random Forest": rf_predictions,
    "Isolation Forest FPR_1": if_predictions_fpr1,
    "Hybrid FPR_1": hybrid_fpr1_predictions,
    "Hybrid FPR_5": hybrid_fpr5_predictions,
}

results = []

for name, predictions in predictions_by_model.items():
    results.append(evaluate_model(name, predictions))

metrics_df = pd.DataFrame(results)

print("\n========== FRIDAY OVERALL RESULTS ==========")
print(metrics_df.to_string(index=False))


# ============================================================
# PER-ATTACK DETECTION
# ============================================================

attack_rows = df[df["Label"] == 1].copy()

attack_results = []

for attack_type, group in attack_rows.groupby("Attack_Type"):

    indices = group.index
    total = len(group)

    for model_name, predictions in predictions_by_model.items():

        detected = int(predictions[indices].sum())

        attack_results.append({
            "Attack_Type": attack_type,
            "Model": model_name,
            "Total": total,
            "Detected": detected,
            "Missed": total - detected,
            "Detection_Rate": detected / total if total else 0,
        })

attack_df = pd.DataFrame(attack_results)

print("\n========== FRIDAY DETECTION BY ATTACK TYPE ==========")

for model_name in predictions_by_model:

    print(f"\n--- {model_name} ---")

    model_results = attack_df[
        attack_df["Model"] == model_name
    ]

    print(
        model_results[
            ["Attack_Type", "Total", "Detected", "Missed", "Detection_Rate"]
        ].to_string(index=False)
    )


# ============================================================
# SAVE REPORTS
# ============================================================

REPORT_DIR.mkdir(parents=True, exist_ok=True)

metrics_path = REPORT_DIR / "friday_day_based_evaluation_metrics.csv"
attacks_path = REPORT_DIR / "friday_day_based_attack_detection.csv"

metrics_df.to_csv(metrics_path, index=False)
attack_df.to_csv(attacks_path, index=False)

print("\n========== FILES SAVED ==========")
print(metrics_path)
print(attacks_path)

print("\nFriday evaluation completed.")
