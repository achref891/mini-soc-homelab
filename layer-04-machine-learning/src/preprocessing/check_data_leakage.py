
from pathlib import Path

import pandas as pd

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

train = pd.read_csv(DATA / "train_stratified.csv")
test = pd.read_csv(DATA / "test_stratified.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]

features = [
    col for col in train.columns
    if col not in metadata
]

train_hashes = pd.util.hash_pandas_object(
    train[features],
    index=False,
)

test_hashes = pd.util.hash_pandas_object(
    test[features],
    index=False,
)

train_set = set(train_hashes)
test_set = set(test_hashes)

overlap = train_set.intersection(test_set)

print("========== DATA LEAKAGE CHECK ==========")
print(f"Training rows: {len(train):,}")
print(f"Testing rows: {len(test):,}")
print(f"Identical feature vectors in both sets: {len(overlap):,}")
print(
    f"Test overlap rate: "
    f"{len(overlap) / len(test_hashes):.2%}"
)
