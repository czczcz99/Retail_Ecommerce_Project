import pandas as pd
from pathlib import Path

# directories
project_root = Path(__file__).resolve().parent.parent
raw_dir = project_root / "data" / "raw"
cleaned_dir = project_root / "data" / "cleaned"

# load raw strategy data
strategies = pd.read_csv(
    raw_dir / "retailer_strategies.csv"
)

print("Retailer strategy data imported.")
print(f"Original shape: {strategies.shape}")

# DATA CLEANING

# standardize col names
strategies.columns = strategies.columns.str.strip()

# remove whitespace
text_columns = [
    "company",
    "strategy_category",
    "strategy_description",
    "report_filename",
    "source_url"
]

for column in text_columns:
    strategies[column] = strategies[column].str.strip()

# convert numeric columns
strategies["fiscal_year"] = pd.to_numeric(
    strategies["fiscal_year"],
    errors="raise"
).astype(int)

strategies["page_number"] = pd.to_numeric(
    strategies["page_number"],
    errors="raise"
).astype(int)

# restrict to 2010-2025
strategies = strategies[
    strategies["fiscal_year"].between(2010, 2025)
]

# remove duplicate observations
strategies = strategies.drop_duplicates()

# sort observations
strategies = strategies.sort_values(
    ["company", "fiscal_year", "strategy_category"]
).reset_index(drop=True)

# DATA VALIDATION

valid_companies = [
    "Walmart",
    "Target",
    "Best Buy"
]

valid_categories = [
    "Omnichannel retail",
    "Fulfillment",
    "Digital infrastructure",
    "Acquisitions",
    "Membership programs",
    "Store optimization",
    "Supply chain",
    "Digital marketplace"
]

# validate company names
if not strategies["company"].isin(valid_companies).all():
    raise ValueError("Invalid retailer name detected.")

# validate strategy categories
if not strategies["strategy_category"].isin(
    valid_categories
).all():
    raise ValueError("Invalid strategy category detected.")

# check for missing values
if strategies.isna().any().any():
    raise ValueError("Missing strategy data detected.")

# check for empty text fields
if strategies[text_columns].eq("").any().any():
    raise ValueError("Empty text field detected.")

# validate page numbers
if (strategies["page_number"] < 1).any():
    raise ValueError("Invalid page number detected.")

# verify referenced annual report files exist
for row in strategies.itertuples(index=False):

    company_folder = row.company.lower().replace(" ", "_")

    report_path = (
        raw_dir
        / "annual_reports"
        / company_folder
        / row.report_filename
    )

    if not report_path.is_file():
        raise FileNotFoundError(
            f"Source report not found: {report_path}"
        )

print("\n--- CLEANED DATA SUMMARY ---")
print(f"Cleaned shape: {strategies.shape}")

print("\nMissing values:")
print(strategies.isna().sum())

print("\nObservations by retailer:")
print(strategies["company"].value_counts())

print("\nObservations by strategy category:")
print(strategies["strategy_category"].value_counts())

print("\nObservations by fiscal year:")
print(strategies["fiscal_year"].value_counts().sort_index())


# EXPORT CLEANED DATA

output_path = cleaned_dir / "retailer_strategies.csv"

strategies.to_csv(output_path, index=False)

print(f"\nCleaned data saved to: {output_path}")
print("Strategy cleaning completed.")