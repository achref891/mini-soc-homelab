
from pathlib import Path
import joblib
import pandas as pd

MODEL_PATH = Path(
    "layer-04-machine-learning/models/random_forest.joblib"
)

OUTPUT_PATH = Path(
    "layer-04-machine-learning/reports/feature_importance.csv"
)

artifact = joblib.load(MODEL_PATH)

model = artifact["model"]
features = artifact["features"]

importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_,
})

importance = importance.sort_values(
    "Importance", ascending=False
)

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
importance.to_csv(OUTPUT_PATH, index=False)

print("========== TOP 20 FEATURES ==========")
print(importance.head(20).to_string(index=False))

print(f"\nSaved: {OUTPUT_PATH}")
