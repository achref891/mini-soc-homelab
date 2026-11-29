
from pathlib import Path
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, f1_score

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

train = pd.read_csv(DATA / "train_threshold.csv")
validation = pd.read_csv(DATA / "validation_threshold.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [c for c in train.columns if c not in metadata]

model = RandomForestClassifier(
    n_estimators=200,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1,
)

model.fit(train[features], train["Label"])

attack_index = list(model.classes_).index(1)

validation["Probability"] = model.predict_proba(
    validation[features]
)[:, attack_index]

validation["Prediction"] = (
    validation["Probability"] >= 0.5
).astype(int)

print("========== VALIDATION BY ATTACK FAMILY ==========")

for attack, group in validation.groupby("Attack_Type"):
    y_true = group["Label"]
    y_pred = group["Prediction"]

    if y_true.sum() == 0:
        continue

    print(f"\n========== {attack} ==========")
    print("Samples:", len(group))
    print("Detected:", int(y_pred.sum()))
    print("Missed:", int(((y_true == 1) & (y_pred == 0)).sum()))
    print("Precision:", round(
        precision_score(y_true, y_pred, zero_division=0), 4
    ))
    print("Recall:", round(
        recall_score(y_true, y_pred, zero_division=0), 4
    ))
    print("F1:", round(
        f1_score(y_true, y_pred, zero_division=0), 4
    ))
    print("Median attack probability:", round(
        group["Probability"].median(), 4
    ))
