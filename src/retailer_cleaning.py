from pathlib import Path
import pandas as pd

# directories
project_root = Path(__file__).resolve().parent.parent
raw_dir = project_root / "data" / "raw"
cleaned_dir = project_root / "data" / "cleaned"

cleaned_dir.mkdir(parents=True, exist_ok=True)

# load retailer datasets
walmart = pd.read_csv(raw_dir / "walmart_financials.csv")
target = pd.read_csv(raw_dir / "target_financials.csv")
best_buy = pd.read_csv(raw_dir / "best_buy_financials.csv")

# combine datasets
retailers = pd.concat(
    [walmart, target, best_buy],
    ignore_index=True
)

# remove whitespace from col names
retailers.columns = retailers.columns.str.strip()

# clean company names
retailers["company"] = retailers["company"].str.strip()

# convert financial columns to numeric values
numeric_columns = [
    "fiscal_year",
    "revenue_millions_usd",
    "operating_income_millions_usd",
    "net_income_millions_usd",
    "online_sales_millions_usd"
]

for column in numeric_columns:
    retailers[column] = pd.to_numeric(
        retailers[column],
        errors="raise"
    )

# convert fiscal year-end dates
retailers["fiscal_year_end"] = pd.to_datetime(
    retailers["fiscal_year_end"],
    errors="raise"
)

# align retailer fiscal years with census calendar years
retailers["calendar_year"] = (
    retailers["fiscal_year_end"].dt.year - 1
)

# restrict to 2010-2025
retailers = retailers[retailers["fiscal_year"].between(2010, 2025)].copy()

# remove duplicate rows
retailers = retailers.drop_duplicates()

# check for duplicate company-year records
if retailers.duplicated(
    subset=["company", "fiscal_year"]
).any():
    raise ValueError("Duplicate company-year records found.")

# Sort dataset
retailers = retailers.sort_values(["company", "fiscal_year"]).reset_index(drop=True)

# operating profit margin
retailers["operating_margin_pct"] = (
    retailers["operating_income_millions_usd"]
    / retailers["revenue_millions_usd"]
) * 100

# net profit margin
retailers["net_margin_pct"] = (
    retailers["net_income_millions_usd"]
    / retailers["revenue_millions_usd"]
) * 100

# annual revenue growth
retailers["revenue_growth_pct"] = (
    retailers.groupby("company")["revenue_millions_usd"]
    .pct_change(fill_method=None) * 100
)

# find growth rates affected by unequal reporting periods
transition_mask = (
    (retailers["company"] == "Best Buy")
    & (retailers["fiscal_year"].isin([2013, 2014]))
)

# exclude non-comparable growth rates from  analysis
retailers.loc[
    transition_mask,
    "revenue_growth_pct"
] = float("nan")

# export cleaned dataset
retailers.to_csv(
    cleaned_dir / "retailer_financials.csv",
    index=False
)

print("\n--- RETAILER DATA VALIDATION ---")

print("\nDataset dimensions:")
print(retailers.shape)

print("\nRecords per company:")
print(retailers.groupby("company").size())

print("\nMissing values:")
print(retailers.isna().sum())

print("\nFiscal year coverage:")
print(
    retailers.groupby("company")["fiscal_year"]
    .agg(["min", "max", "nunique"])
)

print("\nCleaned retailer dataset saved.")