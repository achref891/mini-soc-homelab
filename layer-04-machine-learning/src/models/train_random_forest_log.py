
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODEL_DIR = BASE / "models" / "random_forest_log"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

THRESHOLD = 0.10
RANDOM_STATE = 42

LOG_FEATURES = [
    "Destination Port",
    "Flow Duration",
    "Flow IAT Mean",
    "Flow IAT Max",
    "Fwd IAT Max",
    "Flow Packets/s",
    "Init_Win_bytes_forward",
]

train = pd.read_csv(DATA / "train_monday_wednesday.csv")
validation = pd.read_csv(DATA / "validation_thursday.csv")

features = [
    col for col in train.columns
    if col not in ["Label", "Attack_Type", "Source_Day"]
]

def transform(df):
    result = df.copy()

    for feature in LOG_FEATURES:
        result[feature] = np.log1p(
            result[feature].abs()
        )

    return result

X_train = transform(train[features])
y_train = train["Label"]

X_val = transform(validation[features])
y_val = validation["Label"]

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

model.fit(X_train, y_train)

probabilities = model.predict_proba(X_val)[:, 1]
predictions = (probabilities >= THRESHOLD).astype(int)

tn, fp, fn, tp = confusion_matrix(
    y_val, predictions, labels=[0, 1]
).ravel()

print("\n========== LOG RF - THURSDAY VALIDATION ==========")
print(f"Threshold: {THRESHOLD}")
print(f"Accuracy:  {accuracy_score(y_val, predictions):.4f}")
print(f"Precision: {precision_score(y_val, predictions, zero_division=0):.4f}")
print(f"Recall:    {recall_score(y_val, predictions, zero_division=0):.4f}")
print(f"F1-score:  {f1_score(y_val, predictions, zero_division=0):.4f}")
print(f"TN={tn} FP={fp} FN={fn} TP={tp}")

output = MODEL_DIR / "random_forest_log.joblib"

joblib.dump(
    {
        "model": model,
        "features": features,
        "log_features": LOG_FEATURES,
        "threshold": THRESHOLD,
        "training_days": ["Monday", "Tuesday", "Wednesday"],
        "validation_day": "Thursday",
    },
    output,
)

print(f"\nModel saved: {output}")
