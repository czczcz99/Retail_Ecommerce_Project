import pandas as pd

columns = [
    "quarter",
    "total_retail_sales",
    "ecommerce_sales",
    "ecommerce_share",
    "total_retail_qoq_change",
    "ecommerce_qoq_change",
    "total_retail_yoy_change",
    "ecommerce_yoy_change"
]

df = pd.read_csv(
    "data/raw/census_ecommerce_adjusted.txt",
    sep="/",
    header=None,
    names=columns
)

# remove whitespace
df["quarter"] = df["quarter"].str.strip()

# extract year
df["year"] = pd.to_numeric(
    df["quarter"].str.extract(r"(\d{4})")[0],
    errors="coerce"
)

# filter to 2010-2025
df = df[df["year"].between(2010, 2025)].copy()

df["year"] = df["year"].astype(int)

# clean and convert numerical columns
for column in columns[1:]:
    df[column] = (
        df[column]
        .astype(str)
        .str.replace("(p)", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# remove dupe rows
df = df.drop_duplicates()

# save cleaned data
df.to_csv(
    "data/cleaned/census_ecommerce_adjusted.csv",
    index=False
)

print("--- CENSUS DATA CLEANING COMPLETE ---")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\nFirst five records:")
print(df.head().to_string(index=False))

print("\nMissing values:")
print(df.isna().sum())
