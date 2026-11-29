
from pathlib import Path
import joblib
import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"
MODELS = BASE / "models"

test = pd.read_csv(DATA / "test_friday.csv")

model_data = joblib.load(
    MODELS / "random_forest.joblib"
)

model = model_data["model"]
features = model_data["features"]

X_test = test[features]
predictions = model.predict(X_test)

test = test.copy()
test["Prediction"] = predictions

# False negatives: real attacks classified as BENIGN
false_negatives = test[
    (test["Label"] == 1) &
    (test["Prediction"] == 0)
]

print("========== FALSE NEGATIVES BY ATTACK TYPE ==========")
print(false_negatives["Attack_Type"].value_counts())

for attack in ["Bot", "DDoS", "PortScan"]:
    subset = false_negatives[
        false_negatives["Attack_Type"] == attack
    ]

    print(f"\n========== {attack} FALSE NEGATIVES ==========")
    print(f"Count: {len(subset)}")

    if subset.empty:
        continue

    print("\nFeature medians:")
    print(
        subset[features]
        .median()
        .sort_values(ascending=False)
        .head(15)
        .to_string()
    )

# Save examples for later investigation
output = BASE / "reports" / "false_negatives_friday.csv"
output.parent.mkdir(parents=True, exist_ok=True)

false_negatives.to_csv(output, index=False)

print(f"\nFalse negatives saved to: {output}")
