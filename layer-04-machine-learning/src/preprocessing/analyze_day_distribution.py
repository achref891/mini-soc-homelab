
from pathlib import Path
import pandas as pd

DATA = Path(
    "layer-04-machine-learning/datasets/processed/"
    "cic_ids2017_clean.csv"
)

df = pd.read_csv(DATA)

print("========== ROWS PER DAY ==========")
print(df.groupby("Source_Day").size())

print("\n========== BENIGN / ATTACK PER DAY ==========")
print(
    pd.crosstab(
        df["Source_Day"],
        df["Label"],
        margins=True
    )
)

print("\n========== ATTACK TYPES PER DAY ==========")
print(
    pd.crosstab(
        df["Source_Day"],
        df["Attack_Type"]
    ).to_string()
)
