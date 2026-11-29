
from pathlib import Path
import pandas as pd

BASE_DIR = Path("layer-04-machine-learning")
DATA_DIR = BASE_DIR / "datasets" / "processed"

INPUT = DATA_DIR / "cic_ids2017_clean.csv"

TEST_DAY = "Friday"

print("Loading cleaned dataset...")
df = pd.read_csv(INPUT)

# Separate metadata, features and target
X = df.drop(columns=["Label", "Source_Day"])
y = df["Label"]
days = df["Source_Day"]

# Split by capture day
train_mask = days != TEST_DAY
test_mask = days == TEST_DAY

X_train = X.loc[train_mask]
X_test = X.loc[test_mask]

y_train = y.loc[train_mask]
y_test = y.loc[test_mask]

# Save independent datasets
X_train.to_csv(DATA_DIR / "X_train_by_day.csv", index=False)
X_test.to_csv(DATA_DIR / "X_test_by_day.csv", index=False)

y_train.to_csv(DATA_DIR / "y_train_by_day.csv", index=False)
y_test.to_csv(DATA_DIR / "y_test_by_day.csv", index=False)

print("\n========== INDEPENDENT SPLIT ==========")
print(f"Training days: {sorted(days[train_mask].unique())}")
print(f"Testing day: {TEST_DAY}")

print(f"\nTraining samples: {len(X_train):,}")
print(f"Testing samples: {len(X_test):,}")
print(f"Features: {X_train.shape[1]}")

print("\nTraining class distribution:")
print(y_train.value_counts().sort_index())

print("\nTesting class distribution:")
print(y_test.value_counts().sort_index())

print("\nIndependent split successfully generated.")
