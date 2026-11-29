
from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODEL_DIR = BASE / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load independent datasets
train = pd.read_csv(DATA / "train_independent.csv")
test = pd.read_csv(DATA / "test_friday.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [col for col in train.columns if col not in metadata]

# Train only on BENIGN traffic
X_train = train.loc[train["Label"] == 0, features]
X_test = test[features]
y_test = test["Label"]

print("Training Isolation Forest...")
print(f"BENIGN training samples: {len(X_train):,}")
print(f"Test samples: {len(X_test):,}")
print(f"Features: {len(features)}")

model = IsolationForest(
    n_estimators=200,
    contamination="auto",
    random_state=42,
    n_jobs=-1,
)

model.fit(X_train)

# Isolation Forest: -1 = anomaly, +1 = normal
raw_predictions = model.predict(X_test)
y_pred = (raw_predictions == -1).astype(int)

print("\n========== ISOLATION FOREST RESULTS ==========")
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

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Detection performance by attack type
print("\n========== PERFORMANCE BY ATTACK TYPE ==========")

results = test[test["Label"] == 1].copy()
results["Predicted"] = y_pred[test["Label"].to_numpy() == 1]

for attack, group in results.groupby("Attack_Type"):
    detected = int((group["Predicted"] == 1).sum())
    missed = int((group["Predicted"] == 0).sum())

    print(
        f"{attack}: {detected / len(group):.2%} detected "
        f"({detected}/{len(group)}), {missed} missed"
    )

# Save model and feature order
joblib.dump(
    {
        "model": model,
        "features": features,
    },
    MODEL_DIR / "isolation_forest.joblib",
)

print("\nModel saved: models/isolation_forest.joblib")
