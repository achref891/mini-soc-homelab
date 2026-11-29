
from pathlib import Path
import pandas as pd

INPUT = Path(
    "layer-04-machine-learning/datasets/processed/cic_ids2017_binary.csv"
)

OUTPUT = Path(
    "layer-04-machine-learning/datasets/processed/cic_ids2017_clean.csv"
)

print("Loading dataset...")
df = pd.read_csv(INPUT)

initial_rows = len(df)

# Separate metadata from numerical features
metadata_columns = ["Source_Day", "Attack_Type"]

feature_columns = [
    col for col in df.columns
    if col not in ["Label"] + metadata_columns
]

# Remove feature combinations with conflicting binary labels
label_counts = df.groupby(
    feature_columns, dropna=False
)["Label"].transform("nunique")

conflicts = label_counts > 1
conflict_rows = int(conflicts.sum())

df = df.loc[~conflicts].copy()

# Remove exact duplicates within the same day and attack type
duplicate_columns = (
    feature_columns + ["Label", "Source_Day", "Attack_Type"]
)

before_duplicates = len(df)
df = df.drop_duplicates(subset=duplicate_columns)
duplicates_removed = before_duplicates - len(df)

# Save cleaned dataset
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT, index=False)

print("\n========== CLEANING SUMMARY ==========")
print(f"Initial rows: {initial_rows:,}")
print(f"Conflicting rows removed: {conflict_rows:,}")
print(f"Duplicates removed: {duplicates_removed:,}")
print(f"Final rows: {len(df):,}")
print(f"Numeric features: {len(feature_columns)}")

print("\nBinary class distribution:")
print(df["Label"].value_counts().sort_index())

print("\nAttack type distribution:")
print(df["Attack_Type"].value_counts().to_string())

print("\nCapture day distribution:")
print(df["Source_Day"].value_counts().sort_index())

print(f"\nOutput: {OUTPUT}")
