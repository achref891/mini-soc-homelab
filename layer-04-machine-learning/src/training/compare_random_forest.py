
from pathlib import Path
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

DATA = Path("layer-04-machine-learning/datasets/processed")

train = pd.read_csv(DATA / "train_independent.csv")
test = pd.read_csv(DATA / "test_friday.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]

all_features = [
    col for col in train.columns
    if col not in metadata
]

experiments = {
    "Model A - All 77 features": all_features,
    "Model B - Without Destination Port": [
        col for col in all_features
        if col != "Destination Port"
    ],
}

for name, features in experiments.items():

    print(f"\n========== {name} ==========")

    X_train = train[features]
    y_train = train["Label"]

    X_test = test[features]
    y_test = test["Label"]

    model = RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    print(f"Features: {len(features)}")
    print(f"Accuracy: {accuracy_score(y_test, predictions):.4f}")

    print("\nClassification report:")
    print(classification_report(
        y_test,
        predictions,
        target_names=["BENIGN", "ATTACK"],
        digits=4,
        zero_division=0,
    ))

    print("Confusion matrix:")
    print(confusion_matrix(y_test, predictions))
