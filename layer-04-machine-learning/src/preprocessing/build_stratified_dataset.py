
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

BASE_DIR = Path("layer-04-machine-learning")
DATA_DIR = BASE_DIR / "datasets" / "processed"

RANDOM_STATE = 42
TEST_SIZE = 0.20

print("Loading cleaned CIC-IDS2017 dataset...")

df = pd.read_csv(DATA_DIR / "cic_ids2017_clean.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [col for col in df.columns if col not in metadata]

print(f"Original rows: {len(df):,}")

# Check for identical features with conflicting binary labels
label_counts = df.groupby(features, dropna=False)["Label"].nunique()

if (label_counts > 1).any():
    raise ValueError(
        "Conflicting labels found for identical feature vectors."
    )

# Remove identical feature vectors
df = df.drop_duplicates(subset=features).copy()

print(f"Rows after deduplication: {len(df):,}")

# Split while preserving each attack category
train, test = train_test_split(
    df,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE,
    stratify=df["Attack_Type"],
)

train.to_csv(DATA_DIR / "train_stratified.csv", index=False)
test.to_csv(DATA_DIR / "test_stratified.csv", index=False)

print("\n========== STRATIFIED DATASET ==========")
print(f"Training rows: {len(train):,}")
print(f"Testing rows: {len(test):,}")

print("\nTraining distribution:")
print(train["Attack_Type"].value_counts())

print("\nTesting distribution:")
print(test["Attack_Type"].value_counts())

print("\nDatasets saved successfully.")
