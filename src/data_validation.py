import pandas as pd
import numpy as np
import sqlite3

from pathlib import Path

# directories
project_root = Path(__file__).resolve().parent.parent
raw_dir = project_root / "data" / "raw"
cleaned_dir = project_root / "data" / "cleaned"
sources_dir = project_root / "data" / "sources"
database_dir = project_root / "data" / "database"

# load datasets
census = pd.read_csv(
    cleaned_dir / "census_ecommerce_adjusted.csv"
)

retailers = pd.read_csv(
    cleaned_dir / "retailer_financials.csv"
)

combined = pd.read_csv(
    cleaned_dir / "combined_analysis.csv"
)

strategies = pd.read_csv(
    cleaned_dir / "retailer_strategies.csv"
)

sources = pd.read_csv(
    sources_dir / "retailer_sources.csv"
)

# validation results
validation_results = []


def validate(description, condition):

    passed = bool(condition)

    validation_results.append({
        "validation_check": description,
        "status": "PASS" if passed else "FAIL"
    })

    print(f"{'PASS' if passed else 'FAIL'}: {description}")


# CENSUS DATA VALIDATION

print("\n--- CENSUS DATA VALIDATION ---")

validate(
    "64 quarterly observations",
    len(census) == 64
)

validate(
    "No missing Census values",
    not census.isna().any().any()
)

validate(
    "No duplicate quarters",
    not census["quarter"].duplicated().any()
)

validate(
    "Complete year coverage from 2010 to 2025",
    set(census["year"]) == set(range(2010, 2026))
)

validate(
    "Four quarters per year",
    census.groupby("year").size().eq(4).all()
)

validate(
    "Positive retail and e-commerce sales",
    (
        (census["total_retail_sales"] > 0) &
        (census["ecommerce_sales"] > 0)
    ).all()
)

validate(
    "E-commerce sales do not exceed total retail sales",
    (
        census["ecommerce_sales"] <=
        census["total_retail_sales"]
    ).all()
)

validate(
    "E-commerce shares between 0 and 100",
    census["ecommerce_share"].between(0, 100).all()
)

calculated_share = (
    census["ecommerce_sales"] /
    census["total_retail_sales"] * 100
)

validate(
    "Reported e-commerce shares match calculated shares",
    np.allclose(
        census["ecommerce_share"],
        calculated_share,
        atol=0.051,
        rtol=0
    )
)


# RETAILER DATA VALIDATION

print("\n--- RETAILER DATA VALIDATION ---")

validate(
    "48 retailer financial observations",
    len(retailers) == 48
)

validate(
    "Correct retailer names",
    set(retailers["company"]) ==
    {"Walmart", "Target", "Best Buy"}
)

validate(
    "16 financial observations per retailer",
    retailers.groupby("company").size().eq(16).all()
)

validate(
    "Complete fiscal-year coverage for each retailer",
    all(
        set(group["fiscal_year"]) == set(range(2010, 2026))
        for _, group in retailers.groupby("company")
    )
)

validate(
    "No duplicate company and fiscal-year combinations",
    not retailers.duplicated(
        subset=["company", "fiscal_year"]
    ).any()
)

required_financial_columns = [
    "company",
    "fiscal_year",
    "calendar_year",
    "fiscal_year_end",
    "revenue_millions_usd",
    "operating_income_millions_usd",
    "net_income_millions_usd"
]

validate(
    "No missing required financial values",
    not retailers[
        required_financial_columns
    ].isna().any().any()
)

validate(
    "All retailer revenue values are positive",
    (retailers["revenue_millions_usd"] > 0).all()
)

validate(
    "32 available online sales observations",
    retailers["online_sales_millions_usd"].notna().sum() == 32
)

validate(
    "Online sales values are nonnegative",
    (
        retailers["online_sales_millions_usd"]
        .dropna() >= 0
    ).all()
)

validate(
    "Online sales and geographic scope availability agree",
    retailers["online_sales_millions_usd"].notna().equals(
        retailers["online_sales_scope"].notna()
    )
)

validate(
    "Five expected missing revenue growth observations",
    retailers["revenue_growth_pct"].isna().sum() == 5
)

# verify calculated financial margins
calculated_operating_margin = (
    retailers["operating_income_millions_usd"] /
    retailers["revenue_millions_usd"] * 100
)

calculated_net_margin = (
    retailers["net_income_millions_usd"] /
    retailers["revenue_millions_usd"] * 100
)

validate(
    "Operating margin calculations are correct",
    np.allclose(
        retailers["operating_margin_pct"],
        calculated_operating_margin
    )
)

validate(
    "Net margin calculations are correct",
    np.allclose(
        retailers["net_margin_pct"],
        calculated_net_margin
    )
)

# verify fiscal-year alignment
fiscal_dates = pd.to_datetime(
    retailers["fiscal_year_end"],
    errors="coerce"
)

validate(
    "All fiscal-year ending dates are valid",
    fiscal_dates.notna().all()
)

validate(
    "Calendar-year alignment is consistent",
    (
        retailers["calendar_year"] ==
        fiscal_dates.dt.year - 1
    ).all()
)


# COMBINED DATA VALIDATION

print("\n--- COMBINED DATA VALIDATION ---")

validate(
    "46 combined financial and Census observations",
    len(combined) == 46
)

validate(
    "No duplicate company and calendar-year combinations",
    not combined.duplicated(
        subset=["company", "calendar_year"]
    ).any()
)

validate(
    "Combined calendar years within analysis period",
    combined["calendar_year"].between(2010, 2025).all()
)

validate(
    "No missing national sales values after join",
    not combined[
        [
            "national_retail_sales",
            "national_ecommerce_sales",
            "national_ecommerce_share"
        ]
    ].isna().any().any()
)

validate(
    "Expected combined observations per company",
    combined.groupby("company").size().to_dict() ==
    {"Best Buy": 15, "Target": 16, "Walmart": 15}
)


# STRATEGY DATA VALIDATION

print("\n--- STRATEGY DATA VALIDATION ---")

validate(
    "30 strategy observations",
    len(strategies) == 30
)

validate(
    "10 strategy observations per retailer",
    strategies.groupby("company").size().eq(10).all()
)

validate(
    "No missing strategy values",
    not strategies.isna().any().any()
)

validate(
    "No duplicate strategy observations",
    not strategies.duplicated().any()
)

validate(
    "Eight unique strategy categories",
    strategies["strategy_category"].nunique() == 8
)

validate(
    "Strategy years within analysis period",
    strategies["fiscal_year"].between(2010, 2025).all()
)

validate(
    "All strategy page numbers are positive",
    (strategies["page_number"] > 0).all()
)

financial_keys = set(
    zip(retailers["company"], retailers["fiscal_year"])
)

strategy_keys = set(
    zip(strategies["company"], strategies["fiscal_year"])
)

validate(
    "All strategies match retailer financial records",
    strategy_keys.issubset(financial_keys)
)


# SOURCE DOCUMENTATION VALIDATION

print("\n--- SOURCE DOCUMENTATION VALIDATION ---")

validate(
    "80 financial source records",
    len(sources) == 80
)

validate(
    "No missing financial source information",
    not sources.isna().any().any()
)

validate(
    "No duplicate financial source records",
    not sources.duplicated().any()
)

validate(
    "Expected source records per company",
    sources.groupby("company").size().to_dict() ==
    {"Best Buy": 29, "Target": 29, "Walmart": 22}
)

source_keys = set(
    zip(sources["company"], sources["fiscal_year"])
)

validate(
    "All retailer financial years have source references",
    financial_keys.issubset(source_keys)
)

# verify referenced annual report files
company_folders = {
    "Walmart": "walmart",
    "Target": "target",
    "Best Buy": "best_buy"
}


def report_exists(row):

    report_path = (
        raw_dir /
        "annual_reports" /
        company_folders[row["company"]] /
        row["report_filename"]
    )

    return report_path.is_file()


validate(
    "All referenced financial reports exist",
    sources.apply(report_exists, axis=1).all()
)

validate(
    "All referenced strategy reports exist",
    strategies.apply(report_exists, axis=1).all()
)


# DATABASE VALIDATION

print("\n--- DATABASE VALIDATION ---")

database_path = database_dir / "retail_ecommerce.db"

if not database_path.is_file():
    raise FileNotFoundError(database_path)

conn = sqlite3.connect(database_path)

database_integrity = conn.execute(
    "PRAGMA integrity_check"
).fetchone()[0]

validate(
    "SQLite database integrity check",
    database_integrity == "ok"
)

expected_tables = {
    "census_ecommerce": 64,
    "retailer_financials": 48,
    "retailer_strategies": 30
}

for table, expected_count in expected_tables.items():

    actual_count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    validate(
        f"{table} contains {expected_count} records",
        actual_count == expected_count
    )

# verify primary keys
census_schema = q_schema = pd.read_sql_query(
    "PRAGMA table_info(census_ecommerce)", conn
)

retailer_schema = pd.read_sql_query(
    "PRAGMA table_info(retailer_financials)", conn
)

strategy_schema = pd.read_sql_query(
    "PRAGMA table_info(retailer_strategies)", conn
)

validate(
    "Census primary key is correctly defined",
    census_schema.loc[
        census_schema["pk"] > 0, "name"
    ].tolist() == ["quarter"]
)

validate(
    "Retailer composite primary key is correctly defined",
    retailer_schema.loc[
        retailer_schema["pk"] > 0
    ].sort_values("pk")["name"].tolist() ==
    ["company", "fiscal_year"]
)

validate(
    "Strategy primary key is correctly defined",
    strategy_schema.loc[
        strategy_schema["pk"] > 0, "name"
    ].tolist() == ["strategy_id"]
)

# verify foreign key definition
foreign_keys = pd.read_sql_query(
    "PRAGMA foreign_key_list(retailer_strategies)",
    conn
)

validate(
    "Strategy composite foreign key is correctly defined",
    len(foreign_keys) == 2
    and foreign_keys["id"].nunique() == 1
    and set(
        zip(
            foreign_keys["table"],
            foreign_keys["from"],
            foreign_keys["to"]
        )
    ) == {
        ("retailer_financials", "company", "company"),
        ("retailer_financials", "fiscal_year", "fiscal_year")
    }
)

# verify foreign key relationships
foreign_key_errors = pd.read_sql_query(
    "PRAGMA foreign_key_check",
    conn
)

validate(
    "No database foreign key violations",
    foreign_key_errors.empty
)

conn.close()


# EXPORT

validation_summary = pd.DataFrame(validation_results)

validation_summary.to_csv(
    cleaned_dir / "data_validation_results.csv",
    index=False
)

passed_checks = (
    validation_summary["status"] == "PASS"
).sum()

failed_checks = (
    validation_summary["status"] == "FAIL"
).sum()

print("\n--- VALIDATION SUMMARY ---")

print(f"Total checks: {len(validation_summary)}")
print(f"Passed checks: {passed_checks}")
print(f"Failed checks: {failed_checks}")

if failed_checks > 0:
    raise ValueError(
        "Data validation failed. Review validation results."
    )

print("\nAll data validation checks passed.")