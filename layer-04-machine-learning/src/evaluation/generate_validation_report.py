
from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"
REPORTS = BASE / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

# Load Thursday validation data only
data = pd.read_csv(DATA / "validation_thursday.csv")

# Load Random Forest
rf_data = joblib.load(
    MODELS / "random_forest_by_day" /
    "random_forest_by_day.joblib"
)

rf_model = rf_data["model"]
features = rf_data["features"]
rf_threshold = 0.10

# Load Isolation Forest
if_dir = MODELS / "isolation_forest_day_based"

if_model = joblib.load(
    if_dir / "isolation_forest_day_based.joblib"
)

metadata = joblib.load(if_dir / "metadata.joblib")
thresholds = metadata["thresholds"]

# Predictions
X = data[features]
y = data["Label"].astype(int)

rf_scores = rf_model.predict_proba(X)[:, 1]
rf_pred = (rf_scores >= rf_threshold).astype(int)

if_scores = if_model.decision_function(X)

if_pred_1 = (
    if_scores < thresholds["FPR_1"]
).astype(int)

if_pred_5 = (
    if_scores < thresholds["FPR_5"]
).astype(int)

predictions = {
    "Random Forest": rf_pred,
    "Isolation Forest FPR_1": if_pred_1,
    "Isolation Forest FPR_5": if_pred_5,
    "Hybrid OR FPR_1": (
        (rf_pred == 1) | (if_pred_1 == 1)
    ).astype(int),
    "Hybrid OR FPR_5": (
        (rf_pred == 1) | (if_pred_5 == 1)
    ).astype(int),
}


def calculate_metrics(y_true, pred):
    tn, fp, fn, tp = confusion_matrix(
        y_true, pred, labels=[0, 1]
    ).ravel()

    return {
        "accuracy": accuracy_score(y_true, pred),
        "precision": precision_score(
            y_true, pred, zero_division=0
        ),
        "recall": recall_score(
            y_true, pred, zero_division=0
        ),
        "f1": f1_score(
            y_true, pred, zero_division=0
        ),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


# Build report
lines = [
    "# Layer 04 – Machine Learning",
    "",
    "## Thursday Validation Report",
    "",
    "**Dataset:** CIC-IDS2017",
    "",
    "**Training:** Monday–Wednesday",
    "",
    "**Validation:** Thursday",
    "",
    "**Random Forest threshold:** 0.10",
    "",
    "**Isolation Forest thresholds:** calibrated on BENIGN "
    "training data (FPR_1 and FPR_5).",
    "",
    "## 1. Overall Results",
    "",
    "| Model | Accuracy | Precision | Recall | F1 | TN | FP | FN | TP |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
]

all_metrics = {}

for name, pred in predictions.items():
    metrics = calculate_metrics(y, pred)
    all_metrics[name] = metrics

    lines.append(
        f"| {name} "
        f"| {metrics['accuracy']:.4f} "
        f"| {metrics['precision']:.4f} "
        f"| {metrics['recall']:.4f} "
        f"| {metrics['f1']:.4f} "
        f"| {metrics['tn']} "
        f"| {metrics['fp']} "
        f"| {metrics['fn']} "
        f"| {metrics['tp']} |"
    )

# Detection by attack type
lines += [
    "",
    "## 2. Detection by Attack Type",
    "",
    "Detection rate = detected attack flows / total attack flows.",
    "",
    "| Attack Type | Samples | " +
    " | ".join(predictions.keys()) + " |",
    "|---|---:|" + "---:|" * len(predictions),
]

attacks = data[data["Label"] == 1]

for attack_type, group in attacks.groupby("Attack_Type"):
    attack_type = str(attack_type).replace("\ufffd", "–")
    indices = group.index
    total = len(group)
    row = [str(attack_type), str(total)]

    for pred in predictions.values():
        detected = int(pred[indices].sum())
        row.append(f"{detected}/{total} ({detected / total:.1%})")

    lines.append("| " + " | ".join(row) + " |")

# Operational comparison
rf = all_metrics["Random Forest"]
hybrid_1 = all_metrics["Hybrid OR FPR_1"]
hybrid_5 = all_metrics["Hybrid OR FPR_5"]

lines += [
    "",
    "## 3. Operational Comparison",
    "",
    "| Configuration | Recall | Precision | False Positives | False Negatives |",
    "|---|---:|---:|---:|---:|",
]

for name in [
    "Random Forest",
    "Hybrid OR FPR_1",
    "Hybrid OR FPR_5",
]:
    m = all_metrics[name]
    lines.append(
        f"| {name} | {m['recall']:.4f} "
        f"| {m['precision']:.4f} "
        f"| {m['fp']} | {m['fn']} |"
    )

lines += [
    "",
    "## 4. Interpretation",
    "",
    "- Random Forest is the primary supervised detector.",
    "- Isolation Forest provides complementary anomaly detection.",
    "- Hybrid OR increases detection coverage but also increases "
    "false positives.",
    "- FPR_1 is the more conservative hybrid operating point.",
    "- FPR_5 prioritizes recall at a higher false-positive cost.",
    "",
    "## 5. Methodological Limitations",
    "",
    "- Thursday was used for error analysis and configuration comparison.",
    "- These results are exploratory validation results, not an "
    "independent final performance estimate.",
    "- Isolation Forest thresholds were calibrated using BENIGN "
    "training data.",
    "- Calibration FPR is not a guarantee of the actual FPR on Thursday.",
    "- Friday remains reserved as the untouched final test dataset.",
    "- CIC-IDS2017 flow features are not directly interchangeable "
    "with raw Wazuh or Suricata alert fields.",
    "",
    "## 6. Current Architecture",
    "",
    "1. Random Forest: primary detector.",
    "2. Isolation Forest: complementary experimental detector.",
    "3. Hybrid OR: evaluated at FPR_1 and FPR_5.",
    "",
    "The final operating configuration should be selected after "
    "the independent Friday evaluation.",
    "",
]

output = REPORTS / "layer04_thursday_validation_report.md"
output.write_text("\n".join(lines), encoding="utf-8")

print("Report generated:")
print(output)
print("\nModels evaluated:")
for name in predictions:
    print(f"- {name}")
