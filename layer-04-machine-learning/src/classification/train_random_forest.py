
from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

BASE_DIR = Path("layer-04-machine-learning")
DATA_DIR = BASE_DIR / "datasets" / "processed"
MODEL_DIR = BASE_DIR / "models" / "random_forest"

RANDOM_STATE = 42

print("Loading training and testing data...")

X_train = pd.read_csv(DATA_DIR / "X_train.csv")
X_test = pd.read_csv(DATA_DIR / "X_test.csv")

y_train = pd.read_csv(DATA_DIR / "y_train.csv").squeeze("columns")
y_test = pd.read_csv(DATA_DIR / "y_test.csv").squeeze("columns")

print(f"Training samples: {len(X_train):,}")
print(f"Testing samples: {len(X_test):,}")
print(f"Features: {X_train.shape[1]}")

# Initialize Random Forest
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,
    min_samples_split=2,
    min_samples_leaf=1,
    class_weight="balanced",
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

print("\nTraining Random Forest...")
model.fit(X_train, y_train)

# Evaluate model
print("\nEvaluating model...")
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
matrix = confusion_matrix(y_test, y_pred)

print("\n========== RANDOM FOREST RESULTS ==========")
print(f"Accuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        target_names=["BENIGN", "ATTACK"],
        digits=4,
    )
)

print("Confusion Matrix:")
print(matrix)

# Save model and feature metadata
MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(model, MODEL_DIR / "random_forest.joblib")

metadata = {
    "model": "RandomForestClassifier",
    "dataset": "CIC-IDS2017",
    "target": "Binary classification (BENIGN=0, ATTACK=1)",
    "features": X_train.columns.tolist(),
    "random_state": RANDOM_STATE,
    "n_estimators": 200,
}

joblib.dump(metadata, MODEL_DIR / "metadata.joblib")

print("\nModel saved successfully.")
print(f"Model directory: {MODEL_DIR}")
