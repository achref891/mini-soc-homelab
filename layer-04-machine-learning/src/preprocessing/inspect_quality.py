from pathlib import Path
import pandas as pd

folder = Path("layer-04-machine-learning/datasets/raw")

for file in sorted(folder.glob("*.csv")):
    print(f"\n{file.name}")

    headers = pd.read_csv(file, nrows=0).columns
    selected = [
        col for col in headers
        if col.strip() in ["Fwd Header Length", "Fwd Header Length.1"]
    ]

    identical = True
    total = 0

    for chunk in pd.read_csv(file, usecols=selected, chunksize=100_000):
        chunk.columns = chunk.columns.str.strip()

        a = pd.to_numeric(chunk["Fwd Header Length"], errors="coerce")
        b = pd.to_numeric(chunk["Fwd Header Length.1"], errors="coerce")

        if not a.equals(b):
            identical = False

        total += len(chunk)

    print("Rows checked:", total)
    print("Columns identical:", identical)