
from pathlib import Path
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

TEST_FILE = DATA / "test_friday.csv"
OUTPUT = BASE / "reports" / "model_comparison_friday.csv"

METADATA = ["Label", "Attack_Type", "Source_Day"]

print("Loading Friday test dataset...")
test = pd.read_csv(TEST_FILE)

features = [
    col for col in test.columns
    if col not in METADATA
]

X_test = test[features]
y_test = test["Label"]
attack_types = test["Attack_Type"]

print(f"Test rows: {len(test):,}")
print(f"Features: {len(features)}")

results = []
predictions = {}


def evaluate(name, y_pred):
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(
        y_test, y_pred, zero_division=0
    )
    recall = recall_score(
        y_test, y_pred, zero_division=0
    )
    f1 = f1_score(
        y_test, y_pred, zero_division=0
    )

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1,
    })

    predictions[name] = y_pred

    print(f"\n========== {name} ==========")
    print(f"Accuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1-score : {f1:.4f}")

    print("\nConfusion matrix:")
    print(confusion_matrix(y_test, y_pred))

    print("\nClassification report:")
    print(classification_report(
        y_test,
        y_pred,
        target_names=["BENIGN", "ATTACK"],
        zero_division=0,
    ))


# 1. Original Random Forest
rf_path = MODELS / "random_forest.joblib"
rf_data = joblib.load(rf_path)

rf_model = rf_data["model"]
rf_features = rf_data["features"]

if list(rf_features) != features:
    raise ValueError("Random Forest feature mismatch")

evaluate(
    "Random Forest - Original",
    rf_model.predict(X_test[rf_features]),
)


# 2. Random Forest by day
rf_day_path = (
    MODELS / "random_forest" / "random_forest_by_day.joblib"
)

rf_day = joblib.load(rf_day_path)

evaluate(
    "Random Forest - By Day",
    rf_day.predict(X_test[features]),
)


# 3. Isolation Forest
iso_path = (
    MODELS / "isolation_forest" / "isolation_forest.joblib"
)

iso_model = joblib.load(iso_path)

metadata_path = (
    MODELS / "isolation_forest" / "metadata.joblib"
)

iso_metadata = joblib.load(metadata_path)
thresholds = iso_metadata["thresholds"]

scores = iso_model.decision_function(X_test[features])

# Automatic threshold: sklearn prediction
auto_predictions = (iso_model.predict(X_test[features]) == -1).astype(int)

evaluate(
    "Isolation Forest - Auto",
    auto_predictions,
)

# Calibrated thresholds
for threshold_name in ["FPR_1", "FPR_5"]:
    threshold = thresholds[threshold_name]
    y_pred = (scores < threshold).astype(int)

    evaluate(
        f"Isolation Forest - {threshold_name}",
        y_pred,
    )


# 4. Detection rate by attack type
print("\n========== DETECTION RATE BY ATTACK TYPE ==========")

for name, y_pred in predictions.items():
    print(f"\n--- {name} ---")

    attack_df = pd.DataFrame({
        "Attack_Type": attack_types,
        "Prediction": y_pred,
        "Label": y_test,
    })

    rates = (
        attack_df[attack_df["Label"] == 1]
        .groupby("Attack_Type")["Prediction"]
        .agg(["sum", "count", "mean"])
    )

    rates["Detection_Rate"] = rates["mean"] * 100

    for attack, row in rates.iterrows():
        print(
            f"{attack}: "
            f"{int(row['sum'])}/{int(row['count'])} "
            f"({row['Detection_Rate']:.2f}%)"
        )


# 5. Save global comparison
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

comparison = pd.DataFrame(results)
comparison.to_csv(OUTPUT, index=False)

print("\n========== COMPARISON SUMMARY ==========")
print(comparison.to_string(index=False))

print(f"\nResults saved to: {OUTPUT}")
