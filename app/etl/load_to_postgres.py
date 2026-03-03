"""
load_to_postgres.py
-------------------
Loads CSV files into raw_* tables in PostgreSQL.

Includes lightweight data cleansing:
  - Strip whitespace from string columns
  - course_id normalization (uppercase, trim)
  - Validate course_id against master (invalid IDs logged and dropped)
  - Dedup by primary key (reservation_id / survey_id / course_id+date)
  - Handle nulls in numeric columns
"""

import os
import sys
import time
import pandas as pd
from sqlalchemy import create_engine, text

DATA_DIR = os.environ.get("DATA_DIR", "/data")

_ssl = os.environ.get("DB_SSLMODE", "")
_ssl_param = f"?sslmode={_ssl}" if _ssl else ""
DB_URL = (
    f"postgresql+psycopg2://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
    f"@{os.environ['DB_HOST']}:{os.environ['DB_PORT']}/{os.environ['DB_NAME']}{_ssl_param}"
)

# ── DDL ──────────────────────────────────────────────────────────────────────
DDL = """
CREATE TABLE IF NOT EXISTS raw_course_master (
    course_id       TEXT PRIMARY KEY,
    course_name     TEXT NOT NULL,
    area            TEXT,
    duration_hours  NUMERIC(4,1),
    season_tag      TEXT,
    price           INTEGER
);

CREATE TABLE IF NOT EXISTS raw_reservations (
    reservation_id  TEXT PRIMARY KEY,
    course_id       TEXT,
    date            DATE,
    passengers      INTEGER,
    revenue         BIGINT
);

CREATE TABLE IF NOT EXISTS raw_web_traffic (
    date        DATE,
    course_id   TEXT,
    sessions    INTEGER,
    cv          INTEGER,
    cvr         NUMERIC(6,4),
    PRIMARY KEY (date, course_id)
);

CREATE TABLE IF NOT EXISTS raw_surveys (
    survey_id           TEXT PRIMARY KEY,
    course_id           TEXT,
    date                DATE,
    nps                 INTEGER,
    satisfaction_score  INTEGER,
    category            TEXT,
    text                TEXT
);
"""

# ── Cleansing helpers ─────────────────────────────────────────────────────────
def normalize_course_id(series: pd.Series) -> pd.Series:
    """Strip whitespace and uppercase course_id."""
    return series.astype(str).str.strip().str.upper()


def validate_course_ids(df: pd.DataFrame, valid_ids: set, table_name: str) -> pd.DataFrame:
    """Drop rows with unknown course_id and log them."""
    if "course_id" not in df.columns:
        return df
    mask = df["course_id"].isin(valid_ids)
    invalid = df[~mask]
    if not invalid.empty:
        print(f"  [WARN] {table_name}: dropped {len(invalid)} rows with unknown course_id: "
              f"{invalid['course_id'].unique().tolist()}")
    return df[mask].copy()


def clean_strings(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from all string columns."""
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()
    return df


def fill_numeric_nulls(df: pd.DataFrame, cols: list, fill_value=0) -> pd.DataFrame:
    for col in cols:
        if col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                print(f"  [WARN] {col}: filling {null_count} null(s) with {fill_value}")
            df[col] = df[col].fillna(fill_value)
    return df


def clean_course_master(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_strings(df)
    df["course_id"] = normalize_course_id(df["course_id"])
    df = df.drop_duplicates(subset=["course_id"], keep="first")
    df = fill_numeric_nulls(df, ["duration_hours", "price"])
    print(f"  [clean] course_master: {len(df)} rows after cleansing")
    return df


def clean_reservations(df: pd.DataFrame, valid_ids: set) -> pd.DataFrame:
    df = clean_strings(df)
    df["course_id"] = normalize_course_id(df["course_id"])
    df = validate_course_ids(df, valid_ids, "reservations")
    df = df.drop_duplicates(subset=["reservation_id"], keep="first")
    df = fill_numeric_nulls(df, ["passengers", "revenue"])
    df["passengers"] = df["passengers"].clip(lower=0).astype(int)
    df["revenue"]    = df["revenue"].clip(lower=0).astype(int)
    print(f"  [clean] reservations: {len(df)} rows after cleansing")
    return df


def clean_web_traffic(df: pd.DataFrame, valid_ids: set) -> pd.DataFrame:
    df = clean_strings(df)
    df["course_id"] = normalize_course_id(df["course_id"])
    df = validate_course_ids(df, valid_ids, "web_traffic")
    df = df.drop_duplicates(subset=["date", "course_id"], keep="first")
    df = fill_numeric_nulls(df, ["sessions", "cv", "cvr"])
    df["sessions"] = df["sessions"].clip(lower=0).astype(int)
    df["cv"]       = df["cv"].clip(lower=0).astype(int)
    df["cvr"]      = df["cvr"].clip(lower=0.0, upper=1.0)
    print(f"  [clean] web_traffic: {len(df)} rows after cleansing")
    return df


def clean_surveys(df: pd.DataFrame, valid_ids: set) -> pd.DataFrame:
    df = clean_strings(df)
    df["course_id"] = normalize_course_id(df["course_id"])
    df = validate_course_ids(df, valid_ids, "surveys")
    df = df.drop_duplicates(subset=["survey_id"], keep="first")
    df = fill_numeric_nulls(df, ["nps", "satisfaction_score"])
    df["nps"]                = df["nps"].clip(0, 10).astype(int)
    df["satisfaction_score"] = df["satisfaction_score"].clip(1, 5).astype(int)
    print(f"  [clean] surveys: {len(df)} rows after cleansing")
    return df


# ── Loader ───────────────────────────────────────────────────────────────────
def load_table(engine, df: pd.DataFrame, table_name: str, chunk_size: int = 1000):
    """Truncate and reload a raw table."""
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE {table_name}"))
    df.to_sql(table_name, engine, if_exists="append", index=False, chunksize=chunk_size)
    print(f"  Loaded {len(df)} rows into {table_name}")


def wait_for_db(engine, retries: int = 10, delay: float = 2.0):
    for attempt in range(retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("  DB connection established.")
            return
        except Exception as e:
            print(f"  Waiting for DB... (attempt {attempt + 1}/{retries}): {e}")
            time.sleep(delay)
    print("  ERROR: Could not connect to DB after retries.")
    sys.exit(1)


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    print("[load_to_postgres] Starting...")
    engine = create_engine(DB_URL)
    wait_for_db(engine)

    # Create tables
    with engine.begin() as conn:
        conn.execute(text(DDL))
    print("  Tables created (if not exists).")

    # Read CSVs
    print("  Reading CSVs...")
    cm  = pd.read_csv(f"{DATA_DIR}/course_master.csv",  dtype=str)
    res = pd.read_csv(f"{DATA_DIR}/reservations.csv",   dtype=str)
    wt  = pd.read_csv(f"{DATA_DIR}/web_traffic.csv",    dtype=str)
    sv  = pd.read_csv(f"{DATA_DIR}/surveys.csv",         dtype=str)

    # Cast numeric columns (read as str to avoid silent type issues)
    for col in ["duration_hours", "price"]:
        cm[col] = pd.to_numeric(cm[col], errors="coerce")
    for col in ["passengers", "revenue"]:
        res[col] = pd.to_numeric(res[col], errors="coerce")
    for col in ["sessions", "cv", "cvr"]:
        wt[col] = pd.to_numeric(wt[col], errors="coerce")
    for col in ["nps", "satisfaction_score"]:
        sv[col] = pd.to_numeric(sv[col], errors="coerce")

    # Cleanse
    print("  Cleansing data...")
    cm  = clean_course_master(cm)
    valid_ids = set(cm["course_id"].unique())
    res = clean_reservations(res, valid_ids)
    wt  = clean_web_traffic(wt, valid_ids)
    sv  = clean_surveys(sv, valid_ids)

    # Load
    print("  Loading into PostgreSQL...")
    load_table(engine, cm,  "raw_course_master")
    load_table(engine, res, "raw_reservations")
    load_table(engine, wt,  "raw_web_traffic")
    load_table(engine, sv,  "raw_surveys")

    print("[load_to_postgres] Done.")


if __name__ == "__main__":
    main()
