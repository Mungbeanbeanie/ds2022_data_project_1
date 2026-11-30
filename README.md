# Palmer Penguins ETL Pipeline

A containerized ETL pipeline that reads the Palmer Penguins dataset, cleans it,
and saves the **average body mass (kg) by species and island**.

## Architecture

![Architecture diagram](assets/architecture.png)

| Stage | Function | What it does |
|---|---|---|
| Extract | `extract()` | Reads `data/penguins.csv`; `NA` becomes missing |
| Transform | `transform()` | Drops duplicate rows, rejects rows with missing/invalid/non-positive `body_mass_g` (or missing species/island), converts grams → kg, averages by species + island |
| Load | `load()` | Writes `output/penguin_summary.csv` |
| Run | `run()` | Chains the three stages and returns metrics (records read, rejected, written, elapsed time) |

## Data source

`data/penguins.csv` — Palmer Penguins (344 rows, 8 columns, 2 rows with missing body mass).
Downloaded from the [palmerpenguins](https://allisonhorst.github.io/palmerpenguins/) package
([raw CSV](https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv)).

## Commands

Run from the repository root. Only Docker is required.

**Build**
```bash
docker build -t penguins-etl .
```

**Run the pipeline** (mounts `data/` and `output/` from the host)
```bash
docker run --rm -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" penguins-etl
```

Expected console output:
```
records_read: 344
records_rejected: 2
rows_written: 5
elapsed_sec: 0.007
saved: output/penguin_summary.csv
```

**Run the tests** (exits non-zero if any test fails)
```bash
docker run --rm penguins-etl python -m pytest -v
```

## Configuration

None. No environment variables or accounts are needed. Input and output paths
are fixed in `etl.py` (`data/penguins.csv`, `output/penguin_summary.csv`).

## Output

The result is written to **`output/penguin_summary.csv`** on the host. The folder
is mounted into the container, so the file remains after the container exits.
A copy of the expected result is in `expected_output/penguin_summary.csv`:

| species | island | penguins | avg_mass_kg |
|---|---|---|---|
| Adelie | Biscoe | 44 | 3.71 |
| Adelie | Dream | 56 | 3.69 |
| Adelie | Torgersen | 51 | 3.71 |
| Chinstrap | Dream | 68 | 3.73 |
| Gentoo | Biscoe | 123 | 5.08 |

## Tests

`tests/test_etl.py` uses the full sample and a small fixed file, `tests/data/mini.csv`
(6 rows: one duplicate, one `NA` mass, one `abc` mass).

| Test | Verifies |
|---|---|
| `test_extract_reads_records_and_fields` | Sample has 344 rows, the 8 expected columns, first mass = 3750 |
| `test_transform_dedupes_and_averages` | Duplicate counted once; Adelie avg = (3.75 + 3.25) / 2 = 3.5 kg |
| `test_missing_or_invalid_mass_rejected` | `NA` and `abc` masses are dropped; Gentoo keeps 1 penguin at 5.0 kg |
| `test_load_writes_expected_csv` | Saved CSV has the expected columns and values |
| `test_full_pipeline_matches_expected` | Mini file end to end: 6 read, 3 rejected, 2 rows written with exact values |
| `test_sample_run_matches_expected_output` | Full sample output equals `expected_output/penguin_summary.csv` |

## Project layout

```
etl.py                  pipeline code
Dockerfile              image definition
requirements.txt        pandas, pytest
data/penguins.csv       sample input
expected_output/        example result
tests/                  automated tests + mini input
assets/architecture.png diagram
```

## Credits

- **Data:** Horst AM, Hill AP, Gorman KB (2020). *palmerpenguins: Palmer Archipelago (Antarctica) penguin data.* R package, doi:10.5281/zenodo.3960218. Data collected by Dr. Kristen Gorman and the Palmer Station LTER (Gorman KB, Williams TD, Fraser WR, 2014, *PLoS ONE* 9(3): e90081). Released under CC0.
- **Code:** Michael Chung, MIT License (see `LICENSE`). Built with [pandas](https://pandas.pydata.org/) and [pytest](https://pytest.org/).
