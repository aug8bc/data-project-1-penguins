import pandas as pd
from penguin_analysis import extract, transform, load, run

sample = "data/penguins_sample.csv"


def test_extract_reads_expected_rows_and_fields():
    df = extract(sample)
    assert len(df) == 9
    assert {"species", "island", "body_mass_g"} <= set(df.columns)


def test_transform_converts_grams_to_kg_and_averages():
    df = pd.DataFrame({"species": ["Adelie", "Adelie"], "island": ["Biscoe"] * 2,
                       "body_mass_g": [3000, 4000]})
    summary, rejected = transform(df)
    assert summary.loc[0, "avg_body_mass_kg"] == 3.5
    assert rejected == 0


def test_transform_rejects_missing_body_mass():
    df = pd.DataFrame({"species": ["Adelie", "Adelie"], "island": ["Biscoe"] * 2,
                       "body_mass_g": [3000, None]})
    summary, rejected = transform(df)
    assert rejected == 1
    assert summary.loc[0, "penguin_count"] == 1


def test_load_writes_expected_columns(tmp_path):
    df = pd.DataFrame({"species": ["A"], "island": ["B"],
                       "penguin_count": [1], "avg_body_mass_kg": [3.5]})
    out = tmp_path / "out.csv"
    load(df, str(out))
    saved = pd.read_csv(out)
    assert list(saved.columns) == ["species", "island", "penguin_count", "avg_body_mass_kg"]
    assert saved.loc[0, "avg_body_mass_kg"] == 3.5


def test_full_pipeline_matches_expected_output(tmp_path):
    out = tmp_path / "summary.csv"
    metrics = run(sample, str(out))
    pd.testing.assert_frame_equal(pd.read_csv(out),
                                  pd.read_csv("expected/summary_expected.csv"))
    assert metrics["rejected"] == 1