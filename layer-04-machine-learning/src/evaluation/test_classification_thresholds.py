
from pathlib import Path
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

train = pd.read_csv(DATA / "train_threshold.csv")
validation = pd.read_csv(DATA / "validation_threshold.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [col for col in train.columns if col not in metadata]

X_train = train[features]
y_train = train["Label"]

X_val = validation[features]
y_val = validation["Label"]

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1,
)

model.fit(X_train, y_train)

# Probability of the ATTACK class
attack_index = list(model.classes_).index(1)
probabilities = model.predict_proba(X_val)[:, attack_index]

thresholds = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70]

print("========== VALIDATION THRESHOLDS ==========")

for threshold in thresholds:
    predictions = (probabilities >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_val,
        predictions,
        labels=[0, 1],
    ).ravel()

    precision = precision_score(
        y_val, predictions, zero_division=0
    )
    recall = recall_score(
        y_val, predictions, zero_division=0
    )
    f1 = f1_score(
        y_val, predictions, zero_division=0
    )
    fpr = fp / (fp + tn)

    print(f"\nThreshold: {threshold:.2f}")
    print(f"Precision ATTACK: {precision:.4f}")
    print(f"Recall ATTACK:    {recall:.4f}")
    print(f"F1 ATTACK:        {f1:.4f}")
    print(f"False Positive Rate: {fpr:.4f}")
    print(f"TP: {tp} | FP: {fp} | FN: {fn} | TN: {tn}")
