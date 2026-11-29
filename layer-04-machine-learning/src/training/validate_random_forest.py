
from pathlib import Path
import pandas as pd

DATASET = Path(
    "layer-04-machine-learning/datasets/processed/cic_ids2017_clean.csv"
)

df = pd.read_csv(DATASET)

# Separate training and independent test days
train = df[df["Source_Day"] != "Friday"].copy()
test = df[df["Source_Day"] == "Friday"].copy()

# Select numerical model features
metadata = ["Label", "Attack_Type", "Source_Day"]
features = [col for col in df.columns if col not in metadata]

# Remove training rows whose features also appear in Friday
train_hashes = pd.util.hash_pandas_object(
    train[features], index=False
)

test_hashes = set(
    pd.util.hash_pandas_object(test[features], index=False)
)

overlap_mask = train_hashes.isin(test_hashes)
removed = int(overlap_mask.sum())

train = train.loc[~overlap_mask].copy()

print("========== INDEPENDENT VALIDATION SPLIT ==========")
print(f"Training rows: {len(train):,}")
print(f"Friday test rows: {len(test):,}")
print(f"Overlapping training rows removed: {removed:,}")
print(f"Number of features: {len(features)}")

print("\nTraining distribution:")
print(train["Label"].value_counts().sort_index())

print("\nFriday test distribution:")
print(test["Label"].value_counts().sort_index())

print("\nFriday attack types:")
print(
    test[test["Label"] == 1]["Attack_Type"]
    .value_counts()
    .to_string()
)

# Save split datasets
output_dir = Path(
    "layer-04-machine-learning/datasets/processed"
)

train.to_csv(output_dir / "train_independent.csv", index=False)
test.to_csv(output_dir / "test_friday.csv", index=False)

print("\nIndependent split successfully saved.")
