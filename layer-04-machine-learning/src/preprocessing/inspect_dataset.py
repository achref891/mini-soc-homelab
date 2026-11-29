from pathlib import Path
import pandas as pd

folder = Path("layer-04-machine-learning/datasets/raw")

for file in sorted(folder.glob("*.csv")):
    print(f"\n{'=' * 65}\n{file.name}")

    try:
        counts = {}
        for chunk in pd.read_csv(
            file,
            usecols=lambda c: c.strip().lower() == "label",
            chunksize=200_000
        ):
            chunk.columns = chunk.columns.str.strip()
            labels = chunk["Label"].astype(str).str.strip()
            for label, count in labels.value_counts().items():
                counts[label] = counts.get(label, 0) + count

        for label, count in sorted(counts.items()):
            print(f"{label}: {count:,}")

    except Exception as e:
        print(f"ERROR: {e}")
