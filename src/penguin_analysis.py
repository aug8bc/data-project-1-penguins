"""Penguin ETL: extract penguins CSV, transform it, and load mean body mass by species/island."""
import argparse
import logging
import time
import os
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
import pandas as pd

req_columns = ["species", "island", "body_mass_g"]
logging.basicConfig(level=logging.INFO, format="%(message)s")


def extract(path):
    """Read the raw penguins CSV. NA strings become missing values."""
    return pd.read_csv(path)


def transform(df):
    """Clean and summarize. Returns (summary, number_of_rejected_rows)."""
    df = df.drop_duplicates()
    df = df.assign(body_mass_g=pd.to_numeric(df["body_mass_g"], errors="coerce"))
    valid = df.dropna(subset=req_columns)
    rejected = len(df) - len(valid)
    valid = valid.assign(body_mass_kg=valid["body_mass_g"] / 1000)
    summary = (valid.groupby(["species", "island"], as_index=False)
        .agg(penguin_count=("body_mass_kg", "size"), avg_body_mass_kg=("body_mass_kg", "mean")))
    summary["avg_body_mass_kg"] = summary["avg_body_mass_kg"].round(3)
    return summary, rejected


def load(df, path):
    """Save the summary to CSV (creating the folder if needed)."""
    from pathlib import Path
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)

def load_to_database(df, table="penguin_summary"):
    """Write the summary to MySQL using credentials from environment variables."""
    url = URL.create(
        "mysql+pymysql",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3306")),
        database=os.environ["DB_NAME"],
    )
    engine = create_engine(url)
    df.to_sql(table, engine, if_exists="replace", index=False)
    engine.dispose()

def run(input_path, output_path):
    """Run extract, transform, load and return run metrics."""
    start = time.time()
    df = extract(input_path)
    summary, rejected = transform(df)
    load(summary, output_path)
    if os.environ.get("DB_HOST"):
        load_to_database(summary)
    metrics = {"read": len(df), "rejected": rejected,
               "written": len(summary), "seconds": round(time.time() - start, 3)}
    logging.info("Run metrics: %s", metrics)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/penguins_sample.csv")
    parser.add_argument("--output", default="output/summary.csv")
    args = parser.parse_args()
    run(args.input, args.output)