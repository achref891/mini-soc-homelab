
from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODEL_DIR = BASE / "models" / "random_forest_by_day"

train = pd.read_csv(DATA / "train_monday_wednesday.csv")
validation = pd.read_csv(DATA / "validation_thursday.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [c for c in train.columns if c not in metadata]

X_train = train[features]
y_train = train["Label"]

X_val = validation[features]
y_val = validation["Label"]

print("========== TRAINING RANDOM FOREST ==========")
print(f"Training samples: {len(train):,}")
print(f"Validation samples: {len(validation):,}")
print(f"Features: {len(features)}")

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1,
)

model.fit(X_train, y_train)

predictions = model.predict(X_val)

print("\n========== THURSDAY VALIDATION ==========")
print(f"Accuracy: {accuracy_score(y_val, predictions):.4f}")

print("\nClassification Report:")
print(
    classification_report(
        y_val,
        predictions,
        target_names=["BENIGN", "ATTACK"],
        digits=4,
        zero_division=0,
    )
)

print("Confusion Matrix:")
print(confusion_matrix(y_val, predictions))

# Save model separately
MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(
    {
        "model": model,
        "features": features,
        "training_days": ["Monday", "Tuesday", "Wednesday"],
        "validation_day": "Thursday",
        "random_state": 42,
        "n_estimators": 200,
    },
    MODEL_DIR / "random_forest_by_day.joblib",
)

print("\nModel saved successfully.")
