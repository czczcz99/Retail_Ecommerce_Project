import sqlite3
import pandas as pd
from pathlib import Path

# directories
project_root = Path(__file__).resolve().parent.parent
cleaned_dir = project_root / "data" / "cleaned"
database_dir = project_root / "data" / "database"
sql_dir = project_root / "sql"

# create database directory
database_dir.mkdir(parents=True, exist_ok=True)

# define database and schema paths
database_path = database_dir / "retail_ecommerce.db"
schema_path = sql_dir / "schema.sql"

# load cleaned datasets
census = pd.read_csv(
    cleaned_dir / "census_ecommerce_adjusted.csv"
)

retailers = pd.read_csv(
    cleaned_dir / "retailer_financials.csv"
)

strategies = pd.read_csv(
    cleaned_dir / "retailer_strategies.csv"
)

# connect to SQLite database
conn = sqlite3.connect(database_path)
conn.execute("PRAGMA foreign_keys = ON")

# helper function: run a query and return a DataFrame
def q(sql, params=()):
    return pd.read_sql_query(sql, conn, params=params)

# verify foreign keys enabled
assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1, \
    "Foreign keys are not enabled"

# create database schema
schema = schema_path.read_text(encoding="utf-8")
conn.executescript(schema)

# import census data
census.to_sql(
    "census_ecommerce",
    conn,
    if_exists="append",
    index=False
)

# import retailer financial data
retailers.to_sql(
    "retailer_financials",
    conn,
    if_exists="append",
    index=False
)

# import retailer strategy data
strategies.to_sql(
    "retailer_strategies",
    conn,
    if_exists="append",
    index=False
)

# validate database
print("\n--- DATABASE VALIDATION ---")

print("\nDatabase tables:")
print(q("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table';
"""))

print("\nCensus records:")
print(q("""
    SELECT COUNT(*) AS records
    FROM census_ecommerce;
"""))

print("\nRetailer records:")
print(q("""
    SELECT COUNT(*) AS records
    FROM retailer_financials;
"""))

print("\nRecords per company:")
print(q("""
    SELECT company, COUNT(*) AS records
    FROM retailer_financials
    GROUP BY company;
"""))

# verify expected record counts
assert q("SELECT COUNT(*) FROM census_ecommerce").iloc[0, 0] == 64, \
    "Unexpected Census record count"

assert q("SELECT COUNT(*) FROM retailer_financials").iloc[0, 0] == 48, \
    "Unexpected retailer record count"

# validate retailer strategy table
print("\n--- RETAILER STRATEGY TABLE ---")

print(q("""
    SELECT COUNT(*) AS total_records
    FROM retailer_strategies;
"""))

print(q("""
    SELECT
        company,
        COUNT(*) AS strategy_count
    FROM retailer_strategies
    GROUP BY company;
"""))

assert q("""
    SELECT COUNT(*) AS total_records
    FROM retailer_strategies;
""").iloc[0, 0] == 30, \
    "Unexpected retailer strategy record count"

print("Retailer strategy table imported.")

# validate foreign key relationships
foreign_key_errors = q("PRAGMA foreign_key_check")

assert foreign_key_errors.empty, \
    "Foreign key violations detected"

print("\nForeign key validation passed.")

# validate database integrity
integrity_result = conn.execute(
    "PRAGMA integrity_check"
).fetchone()[0]

assert integrity_result == "ok", \
    "Database integrity check failed"

print("Database integrity check passed.")

conn.commit()
conn.close()

print("\nDatabase created.")
print(f"Database location: {database_path}")