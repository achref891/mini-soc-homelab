
from pathlib import Path
import numpy as np
import pandas as pd

RAW_DIR = Path("layer-04-machine-learning/datasets/raw")
OUTPUT = Path("layer-04-machine-learning/datasets/processed/cic_ids2017_binary.csv")

CHUNK_SIZE = 100_000
CHUNK_SAMPLE = 2_000
FILE_LABEL_LIMIT = 10_000
CLASS_LIMIT = 100_000
RANDOM_STATE = 42

all_samples = []

files = sorted(RAW_DIR.glob("*.csv"))

if not files:
    raise FileNotFoundError(f"No CSV files found in {RAW_DIR}")

for file in files:
    print(f"\nProcessing: {file.name}")

    file_samples = []

    for chunk in pd.read_csv(file, chunksize=CHUNK_SIZE):
        chunk.columns = chunk.columns.str.strip()

        # Remove the redundant feature
        chunk = chunk.drop(
            columns=["Fwd Header Length.1"],
            errors="ignore"
        )

        # Normalize original labels
        raw_labels = chunk["Label"].astype(str).str.strip()
        chunk["_raw_label"] = raw_labels

        # Binary target: BENIGN = 0, everything else = 1
        chunk["Label"] = (
            raw_labels.str.upper() != "BENIGN"
        ).astype("int8")

        # Convert features to numeric values
        features = [
            col for col in chunk.columns
            if col not in ["Label", "_raw_label"]
        ]

        chunk[features] = chunk[features].apply(
            pd.to_numeric, errors="coerce"
        )

        # Replace infinite values and remove invalid rows
        chunk[features] = chunk[features].replace(
            [np.inf, -np.inf], np.nan
        )
        chunk = chunk.dropna(subset=features)

        # Sample each original label to preserve attack diversity
        for _, group in chunk.groupby("_raw_label"):
            n = min(len(group), CHUNK_SAMPLE)
            file_samples.append(
                group.sample(n=n, random_state=RANDOM_STATE)
            )

    if not file_samples:
        print("WARNING: No valid rows found.")
        continue

    sampled_file = pd.concat(file_samples, ignore_index=True)
    # Preserve the original capture day for independent validation
    sampled_file["Source_Day"] = file.name.split("-")[0]

    # Limit each original label within this file
    sampled_file = pd.concat(
      [
          group.sample(
              n=min(len(group), FILE_LABEL_LIMIT),
              random_state=RANDOM_STATE
          )
          for _, group in sampled_file.groupby("_raw_label")
      ],
      ignore_index=True
    )

    print(f"Valid sampled rows: {len(sampled_file):,}")
    all_samples.append(sampled_file)

if not all_samples:
    raise RuntimeError("No valid data was produced.")

# Combine all files
data = pd.concat(all_samples, ignore_index=True)

# Balance the final binary dataset
balanced = []

for label in [0, 1]:
    group = data[data["Label"] == label]
    n = min(len(group), CLASS_LIMIT)

    if n == 0:
        raise RuntimeError(f"No samples available for class {label}")

    balanced.append(
        group.sample(n=n, random_state=RANDOM_STATE)
    )

data = pd.concat(balanced, ignore_index=True)

# Remove internal sampling column and shuffle
data = data.rename(columns={"_raw_label": "Attack_Type"})
data = data.sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)

# Save processed dataset
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
data.to_csv(OUTPUT, index=False)

print("\n========== DATASET SUMMARY ==========")
print(f"Output: {OUTPUT}")
print(f"Total rows: {len(data):,}")
print(f"Number of features: {len(data.columns) - 1}")
print("\nClass distribution:")
print(data["Label"].value_counts().sort_index().rename(
    index={0: "BENIGN", 1: "ATTACK"}
))
print("\nDataset successfully generated.")
