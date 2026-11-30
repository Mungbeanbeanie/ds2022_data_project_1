"""Palmer Penguins ETL: average body mass by species and island."""
import time
from pathlib import Path

import pandas as pd

INPUT = Path("data/penguins.csv")
OUTPUT = Path("output/penguin_summary.csv")


def extract(path):
    return pd.read_csv(path, na_values=["NA"])


def transform(df):
    df = df.drop_duplicates()
    #Bad values become NaN
    mass = pd.to_numeric(df["body_mass_g"], errors="coerce")
    #NaN > 0 is False
    clean = df[mass > 0].dropna(subset=["species", "island"])
    clean = clean.assign(body_mass_kg=mass[clean.index] / 1000)
    summary = clean.groupby(["species", "island"], as_index=False).agg(
        penguins=("body_mass_kg", "size"),
        avg_mass_kg=("body_mass_kg", "mean"),
    )
    summary["avg_mass_kg"] = summary["avg_mass_kg"].round(2)
    return summary


def load(df, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def run(input_path=INPUT, output_path=OUTPUT):
    start = time.perf_counter()
    raw = extract(input_path)
    summary = transform(raw)
    load(summary, output_path)
    kept = int(summary["penguins"].sum())
    return {
        "records_read": len(raw),
        "records_rejected": len(raw) - kept,  #duplicates + invalid
        "rows_written": len(summary),
        "elapsed_sec": round(time.perf_counter() - start, 3),
    }


if __name__ == "__main__":
    for name, value in run().items():
        print(f"{name}: {value}")
    print(f"saved: {OUTPUT}")
