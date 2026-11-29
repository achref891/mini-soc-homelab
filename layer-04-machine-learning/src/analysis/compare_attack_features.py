
from pathlib import Path
import pandas as pd

DATA = Path("layer-04-machine-learning/datasets/processed")

train = pd.read_csv(DATA / "train_independent.csv")
test = pd.read_csv(DATA / "test_friday.csv")

metadata = ["Label", "Attack_Type", "Source_Day"]
features = [c for c in train.columns if c not in metadata]

print("========== ATTACK FEATURE COMPARISON ==========")

train_attack = train[train["Label"] == 1]
test_attack = test[test["Label"] == 1]

print("\nTraining attack statistics:")
print(train_attack[features].describe().loc[["mean", "std"]].T.head(15))

print("\nFriday attack statistics:")
print(test_attack[features].describe().loc[["mean", "std"]].T.head(15))

print("\n========== FEATURE DISTRIBUTION SHIFT ==========")

comparison = pd.DataFrame({
    "Training_Mean": train_attack[features].mean(),
    "Friday_Mean": test_attack[features].mean(),
    "Training_Std": train_attack[features].std(),
    "Friday_Std": test_attack[features].std(),
})

comparison["Mean_Difference"] = (
    comparison["Friday_Mean"] - comparison["Training_Mean"]
).abs()

comparison["Relative_Difference"] = (
    comparison["Mean_Difference"] /
    (comparison["Training_Std"] + 1e-9)
)

print(
    comparison.sort_values(
        "Relative_Difference", ascending=False
    ).head(20).to_string()
)
