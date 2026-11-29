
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
MODEL_DIR = BASE / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("Loading stratified datasets...")

train = pd.read_csv(DATA / "train_stratified.csv")
test = pd.read_csv(DATA / "test_stratified.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [col for col in train.columns if col not in metadata]

X_train = train[features]
y_train = train["Label"]

X_test = test[features]
y_test = test["Label"]

print(f"Training samples: {len(X_train):,}")
print(f"Testing samples: {len(X_test):,}")
print(f"Features: {len(features)}")

print("\nTraining Random Forest...")

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1,
)

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("\n========== STRATIFIED RANDOM FOREST RESULTS ==========")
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

print("\n========== PERFORMANCE BY ATTACK TYPE ==========")

results = test[test["Label"] == 1].copy()
results["Predicted"] = y_pred[test["Label"].to_numpy() == 1]

for attack, group in results.groupby("Attack_Type"):
    detected = int((group["Predicted"] == 1).sum())
    total = len(group)

    print(
        f"{attack}: {detected / total:.2%} "
        f"detected ({detected}/{total})"
    )

joblib.dump(
    {
        "model": model,
        "features": features,
    },
    MODEL_DIR / "random_forest_stratified.joblib",
)

print("\nModel saved: models/random_forest_stratified.joblib")
