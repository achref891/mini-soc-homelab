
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

print("Loading independent train/test datasets...")

X_train = pd.read_csv(DATA_DIR / "X_train_by_day.csv")
X_test = pd.read_csv(DATA_DIR / "X_test_by_day.csv")

y_train = pd.read_csv(
    DATA_DIR / "y_train_by_day.csv"
).squeeze("columns")

y_test = pd.read_csv(
    DATA_DIR / "y_test_by_day.csv"
).squeeze("columns")

# Verify feature compatibility
if list(X_train.columns) != list(X_test.columns):
    raise ValueError("Training and testing features do not match.")

print(f"Training samples: {len(X_train):,}")
print(f"Testing samples: {len(X_test):,}")
print(f"Features: {X_train.shape[1]}")

# Train Random Forest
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

# Evaluate on Friday only
print("\nEvaluating on independent Friday data...")
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
matrix = confusion_matrix(y_test, y_pred)

print("\n========== INDEPENDENT VALIDATION ==========")
print(f"Accuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        labels=[0, 1],
        target_names=["BENIGN", "ATTACK"],
        digits=4,
        zero_division=0,
    )
)

print("Confusion Matrix:")
print(matrix)

# Save independent-validation model separately
MODEL_DIR.mkdir(parents=True, exist_ok=True)

model_path = MODEL_DIR / "random_forest_by_day.joblib"
metadata_path = MODEL_DIR / "metadata_by_day.joblib"

joblib.dump(model, model_path)

metadata = {
    "model": "RandomForestClassifier",
    "dataset": "CIC-IDS2017",
    "training_days": ["Monday", "Tuesday", "Wednesday", "Thursday"],
    "testing_day": "Friday",
    "target": "Binary classification (BENIGN=0, ATTACK=1)",
    "features": X_train.columns.tolist(),
    "random_state": RANDOM_STATE,
    "n_estimators": 200,
}

joblib.dump(metadata, metadata_path)

print("\nIndependent-validation model saved.")
print(f"Model: {model_path}")
print(f"Metadata: {metadata_path}")
