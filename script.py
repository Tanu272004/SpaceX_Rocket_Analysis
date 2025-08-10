"""
SpaceX Data Pipeline
File: spacex_data_pipeline.py
Purpose: Fetch SpaceX public API data, normalize it, and output CSV files and optionally load into a MySQL database.
Always saves CSVs by default.
"""

import os
import sys
import time
import logging
from typing import Dict, Any, Optional

import requests
import pandas as pd
from sqlalchemy import create_engine

API_ROOT = "https://api.spacexdata.com/v4"


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def fetch(endpoint: str, params: Optional[Dict[str, Any]] = None, retries: int = 3, backoff: float = 1.0):
    url = f"{API_ROOT.rstrip('/')}/{endpoint.lstrip('/')}"
    for attempt in range(1, retries + 1):
        try:
            logging.info(f"Fetching {url} (attempt {attempt})")
            r = requests.get(url, params=params, timeout=15)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            logging.warning(f"Attempt {attempt} failed: {e}")
            if attempt == retries:
                raise
            time.sleep(backoff * attempt)


def to_df(records: list) -> pd.DataFrame:
    return pd.json_normalize(records) if records else pd.DataFrame()


def save_csv(df: pd.DataFrame, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    logging.info(f"Saved CSV: {path}")


def load_to_mysql(df: pd.DataFrame, table_name: str, mysql_uri: str, if_exists: str = "replace"):
    logging.info(f"Loading DataFrame to MySQL table '{table_name}'")
    engine = create_engine(mysql_uri)
    with engine.begin() as conn:
        df.to_sql(table_name, conn, if_exists=if_exists, index=False, method='multi')
    logging.info("Load complete")


def build_pipeline(output_dir: str, mysql_uri: Optional[str] = None):
    datasets = {
        "launches": fetch("launches"),
        "rockets": fetch("rockets"),
        "payloads": fetch("payloads"),
        "cores": fetch("cores"),
        "ships": fetch("ships"),
    }

    dfs = {name: to_df(data) for name, data in datasets.items()}

    if "rocket" in dfs["launches"].columns:
        dfs["launches"]["rocket_id"] = dfs["launches"]["rocket"]
    if "payloads" in dfs["launches"].columns:
        dfs["launches"]["payloads_list"] = dfs["launches"]["payloads"].apply(lambda x: ",".join(x) if isinstance(x, list) else "")

    timestamp = int(time.time())
    for name, df in dfs.items():
        save_csv(df, os.path.join(output_dir, f"{name}_{timestamp}.csv"))

    if mysql_uri:
        for name, df in dfs.items():
            load_to_mysql(df, name, mysql_uri)

    return dfs


def main():
    setup_logging()
    output_dir = "./data"
    mysql_uri = None  # change if needed
    logging.info("Starting SpaceX data pipeline")

    try:
        results = build_pipeline(output_dir=output_dir, mysql_uri=mysql_uri)
        for name, df in results.items():
            logging.info(f"{name.capitalize()}: {len(df)} records")
    except Exception as e:
        logging.exception("Pipeline failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
