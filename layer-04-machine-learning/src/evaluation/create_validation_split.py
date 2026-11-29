
from pathlib import Path
import pandas as pd

from sklearn.model_selection import train_test_split

BASE = Path("layer-04-machine-learning")
DATA = BASE / "datasets" / "processed"

df = pd.read_csv(DATA / "train_independent.csv")

train, validation = train_test_split(
    df,
    test_size=0.20,
    random_state=42,
    stratify=df["Label"],
)

train.to_csv(DATA / "train_threshold.csv", index=False)
validation.to_csv(DATA / "validation_threshold.csv", index=False)

print("========== VALIDATION SPLIT ==========")
print("Training rows:", len(train))
print("Validation rows:", len(validation))

print("\nTraining distribution:")
print(train["Label"].value_counts())

print("\nValidation distribution:")
print(validation["Label"].value_counts())
