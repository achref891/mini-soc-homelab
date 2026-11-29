from pathlib import Path
import pandas as pd

folder = Path("layer-04-machine-learning/datasets/raw")

for file in sorted(folder.glob("*.csv")):
    df = pd.read_csv(file, nrows=5)
    df.columns = df.columns.str.strip()

    print(f"\n{'=' * 60}")
    print(file.name)
    print("Number of columns:", len(df.columns))
    print("Label column:", [c for c in df.columns if c.lower() == "label"])
    print("Duplicate columns:", df.columns[df.columns.duplicated()].tolist())
    print("Features:")
    print(df.columns.tolist())
