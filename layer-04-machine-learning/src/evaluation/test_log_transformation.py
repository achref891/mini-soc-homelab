
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

train = pd.read_csv(DATA / "train_independent.csv")
test = pd.read_csv(DATA / "test_friday.csv")

features = [
    col for col in train.columns
    if col not in ["Label", "Attack_Type", "Source_Day"]
]

log_features = [
    "Flow Duration",
    "Fwd IAT Max",
    "Fwd IAT Total",
    "Flow IAT Max",
    "Flow IAT Mean",
    "Flow Packets/s",
    "Fwd Packets/s",
    "Bwd Packets/s",
]

X_train = train[features].copy()
X_test = test[features].copy()

X_train_log = X_train.copy()
X_test_log = X_test.copy()

for col in log_features:
    X_train_log[col] = (
        np.sign(X_train_log[col]) *
        np.log1p(np.abs(X_train_log[col]))
    )

    X_test_log[col] = (
        np.sign(X_test_log[col]) *
        np.log1p(np.abs(X_test_log[col]))
    )

y_train = train["Label"]
y_test = test["Label"]

experiments = {
    "Original": (X_train, X_test),
    "Log1p": (X_train_log, X_test_log),
}

for name, (Xtr, Xte) in experiments.items():

    model = RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    model.fit(Xtr, y_train)
    predictions = model.predict(Xte)

    print(f"\n========== {name} ==========")
    print("Accuracy:", round(accuracy_score(y_test, predictions), 4))
    print("Confusion matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification report:")
    print(classification_report(
        y_test,
        predictions,
        target_names=["BENIGN", "ATTACK"],
        digits=4,
    ))

    results = test[["Attack_Type"]].copy()
    results["Prediction"] = predictions

    for attack in ["Bot", "DDoS", "PortScan"]:
        subset = results[results["Attack_Type"] == attack]
        detected = (subset["Prediction"] == 1).sum()

        print(
            f"{attack}: {detected}/{len(subset)} "
            f"({detected / len(subset) * 100:.2f}%)"
        )
