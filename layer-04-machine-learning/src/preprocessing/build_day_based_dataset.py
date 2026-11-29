
from pathlib import Path

import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

source = pd.read_csv(DATA / "cic_ids2017_clean.csv")
friday = pd.read_csv(DATA / "test_friday.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [c for c in source.columns if c not in metadata]

# Separate datasets by day
train = source[
    source["Source_Day"].isin(["Monday", "Tuesday", "Wednesday"])
].copy()

validation = source[
    source["Source_Day"] == "Thursday"
].copy()

# Remove exact feature duplicates between validation and Friday
friday_hashes = set(
    pd.util.hash_pandas_object(
        friday[features], index=False
    )
)

validation_hashes = pd.util.hash_pandas_object(
    validation[features], index=False
)

validation = validation.loc[
    ~validation_hashes.isin(friday_hashes)
].copy()

# Remove training samples overlapping validation or Friday
protected = pd.concat(
    [validation[features], friday[features]],
    ignore_index=True
)

protected_hashes = set(
    pd.util.hash_pandas_object(
        protected, index=False
    )
)

train_hashes = pd.util.hash_pandas_object(
    train[features], index=False
)

before = len(train)

train = train.loc[
    ~train_hashes.isin(protected_hashes)
].copy()

removed = before - len(train)

# Save new datasets
train.to_csv(DATA / "train_monday_wednesday.csv", index=False)
validation.to_csv(DATA / "validation_thursday.csv", index=False)

print("========== DAY-BASED DATASET ==========")
print(f"Training rows: {len(train):,}")
print(f"Validation rows: {len(validation):,}")
print(f"Friday test rows: {len(friday):,}")
print(f"Training duplicates removed: {removed:,}")

for name, df in [
    ("TRAINING", train),
    ("VALIDATION", validation),
    ("FRIDAY TEST", friday),
]:
    print(f"\n========== {name} DISTRIBUTION ==========")
    print(df["Attack_Type"].value_counts().to_string())

print("\nDatasets saved successfully.")
