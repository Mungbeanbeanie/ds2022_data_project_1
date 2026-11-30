"""Tests for the penguins ETL pipeline."""
import pandas as pd

from etl import extract, load, run, transform

MINI = "tests/data/mini.csv"


def test_extract_reads_records_and_fields():
    df = extract("data/penguins.csv")
    assert len(df) == 344
    assert list(df.columns) == [
        "species", "island", "bill_length_mm", "bill_depth_mm",
        "flipper_length_mm", "body_mass_g", "sex", "year",
    ]
    assert df.loc[0, "body_mass_g"] == 3750


def test_transform_dedupes_and_averages():
    #3 Adelie rows, 1 duplicate
    out = transform(extract(MINI))
    adelie = out[out["species"] == "Adelie"].iloc[0]
    assert adelie["penguins"] == 2
    #(3.75 + 3.25) / 2
    assert adelie["avg_mass_kg"] == 3.5


def test_missing_or_invalid_mass_rejected():
    #NA and "abc" dropped
    out = transform(extract(MINI))
    gentoo = out[out["species"] == "Gentoo"].iloc[0]
    assert gentoo["penguins"] == 1
    assert gentoo["avg_mass_kg"] == 5.0


def test_load_writes_expected_csv(tmp_path):
    df = pd.DataFrame({"species": ["Adelie"], "island": ["Dream"],
                       "penguins": [3], "avg_mass_kg": [3.69]})
    path = load(df, tmp_path / "out.csv")
    saved = pd.read_csv(path)
    assert list(saved.columns) == ["species", "island", "penguins", "avg_mass_kg"]
    assert saved.iloc[0].tolist() == ["Adelie", "Dream", 3, 3.69]


def test_full_pipeline_matches_expected(tmp_path):
    out = tmp_path / "summary.csv"
    metrics = run(MINI, out)
    assert metrics["records_read"] == 6
    assert metrics["records_rejected"] == 3  #dup + NA + abc
    assert metrics["rows_written"] == 2
    assert pd.read_csv(out).values.tolist() == [
        ["Adelie", "Torgersen", 2, 3.5],
        ["Gentoo", "Biscoe", 1, 5.0],
    ]


def test_sample_run_matches_expected_output(tmp_path):
    out = tmp_path / "summary.csv"
    run("data/penguins.csv", out)
    expected = pd.read_csv("expected_output/penguin_summary.csv")
    pd.testing.assert_frame_equal(pd.read_csv(out), expected)
