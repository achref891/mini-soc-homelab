
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

INPUT = Path(
    "layer-04-machine-learning/datasets/processed/cic_ids2017_clean.csv"
)

OUTPUT_DIR = Path(
    "layer-04-machine-learning/datasets/processed"
)

RANDOM_STATE = 42
TEST_SIZE = 0.20

print("Loading cleaned dataset...")
df = pd.read_csv(INPUT)

# Separate features and target
X = df.drop(columns=["Label"])
y = df["Label"]

# Stratified train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE,
    stratify=y
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Save datasets
X_train.to_csv(OUTPUT_DIR / "X_train.csv", index=False)
X_test.to_csv(OUTPUT_DIR / "X_test.csv", index=False)
y_train.to_csv(OUTPUT_DIR / "y_train.csv", index=False)
y_test.to_csv(OUTPUT_DIR / "y_test.csv", index=False)

print("\n========== DATA SPLIT SUMMARY ==========")
print(f"Training samples: {len(X_train):,}")
print(f"Testing samples: {len(X_test):,}")
print(f"Number of features: {X_train.shape[1]}")

print("\nTraining class distribution:")
print(y_train.value_counts().sort_index())

print("\nTesting class distribution:")
print(y_test.value_counts().sort_index())

print("\nDataset split successfully.")
