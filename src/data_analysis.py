import sqlite3
import pandas as pd
from pathlib import Path

# directories
project_root = Path(__file__).resolve().parent.parent
database_path = project_root / "data" / "database" / "retail_ecommerce.db"

# connect to the existing database
conn = sqlite3.connect(database_path)
conn.execute("PRAGMA foreign_keys = ON")

# helper function for SQL queries
def q(sql, params=()):
    return pd.read_sql_query(sql, conn, params=params)

# display all DF columns
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 150)

# census table
print("\n--- CENSUS DATA ---")

print(q("""
    SELECT *
    FROM census_ecommerce
    LIMIT 5;
"""))

# retailer table
print("\n--- RETAILER DATA ---")

print(q("""
    SELECT *
    FROM retailer_financials
    LIMIT 5;
"""))

# ANALYSIS 1: NATIONAL E-COMMERCE TRENDS

annual_ecommerce = q("""
    SELECT
        year,
        COUNT(*) AS quarters,
        SUM(total_retail_sales) AS annual_retail_sales,
        SUM(ecommerce_sales) AS annual_ecommerce_sales,
        ROUND(
            100.0 * SUM(ecommerce_sales)
            / SUM(total_retail_sales), 2
        ) AS ecommerce_share_pct
    FROM census_ecommerce
    GROUP BY year
    ORDER BY year;
""")

print("\n--- ANNUAL E-COMMERCE TRENDS ---")
print(annual_ecommerce)

# ANALYSIS 2: ANNUAL E-COMMERCE GROWTH

ecommerce_growth = q("""
    WITH annual_sales AS (
        SELECT
            year,
            SUM(ecommerce_sales) AS annual_ecommerce_sales
        FROM census_ecommerce
        GROUP BY year
    )

    SELECT
        year,
        annual_ecommerce_sales,
        LAG(annual_ecommerce_sales) OVER (
            ORDER BY year
        ) AS previous_year_sales,
        ROUND(
            100.0 * (
                annual_ecommerce_sales -
                LAG(annual_ecommerce_sales) OVER (
                    ORDER BY year
                )
            ) / LAG(annual_ecommerce_sales) OVER (
                ORDER BY year
            ), 2
        ) AS ecommerce_growth_pct
    FROM annual_sales
    ORDER BY year;
""")

print("\n--- ANNUAL E-COMMERCE GROWTH ---")
print(ecommerce_growth)

# ANALYSIS 3: RETAILER FINANCIAL PERFORMANCE

retailer_performance = q("""
    SELECT
        company,
        fiscal_year,
        revenue_millions_usd,
        operating_income_millions_usd,
        net_income_millions_usd,
        ROUND(operating_margin_pct, 2) AS operating_margin,
        ROUND(net_margin_pct, 2) AS net_margin,
        ROUND(revenue_growth_pct, 2) AS revenue_growth
    FROM retailer_financials
    ORDER BY company, fiscal_year;
""")

# ANALYSIS 4: RETAILER ONLINE SALES

retailer_online_sales = q("""
    SELECT
        company,
        fiscal_year,
        online_sales_millions_usd,
        online_sales_scope
    FROM retailer_financials
    WHERE online_sales_millions_usd IS NOT NULL
    ORDER BY company, fiscal_year;
""")

print("\n--- RETAILER ONLINE SALES ---")
print(retailer_online_sales)

# ANALYSIS 5: PROFITABILITY COMPARISON

profitability_comparison = q("""
    SELECT
        company,
        ROUND(AVG(operating_margin_pct), 2)
            AS avg_operating_margin,
        ROUND(AVG(net_margin_pct), 2)
            AS avg_net_margin,
        ROUND(MIN(operating_margin_pct), 2)
            AS min_operating_margin,
        ROUND(MAX(operating_margin_pct), 2)
            AS max_operating_margin
    FROM retailer_financials
    GROUP BY company
    ORDER BY avg_operating_margin DESC;
""")

print("\n--- PROFITABILITY COMPARISON ---")
print(profitability_comparison)

# ANALYSIS 6: PANDEMIC-PERIOD COMPARISON

pandemic_comparison = q("""
    SELECT
        company,
        CASE
            WHEN calendar_year <= 2019
                THEN 'Pre-pandemic'
            WHEN calendar_year <= 2022
                THEN 'Pandemic-era'
            ELSE 'Post-pandemic-era'
        END AS period,
        COUNT(*) AS observations,
        ROUND(AVG(revenue_millions_usd), 2)
            AS avg_revenue,
        ROUND(AVG(operating_margin_pct), 2)
            AS avg_operating_margin,
        ROUND(AVG(net_margin_pct), 2)
            AS avg_net_margin,
        ROUND(AVG(revenue_growth_pct), 2)
            AS avg_revenue_growth
    FROM retailer_financials
    WHERE calendar_year BETWEEN 2010 AND 2025
    GROUP BY company, period
    ORDER BY company, MIN(calendar_year);
""")

print("\n--- PANDEMIC-PERIOD COMPARISON ---")
print(pandemic_comparison)

# ANALYSIS 7: CENSUS AND RETAILER COMPARISON

combined_data = q("""
    WITH annual_census AS (
        SELECT
            year,
            SUM(total_retail_sales)
                AS national_retail_sales,
            SUM(ecommerce_sales)
                AS national_ecommerce_sales,
            100.0 * SUM(ecommerce_sales)
                / SUM(total_retail_sales)
                AS national_ecommerce_share
        FROM census_ecommerce
        GROUP BY year
    )

    SELECT
        r.company,
        r.fiscal_year,
        r.fiscal_year_end,
        r.calendar_year,
        r.revenue_millions_usd,
        r.operating_income_millions_usd,
        r.net_income_millions_usd,
        r.online_sales_millions_usd,
        r.online_sales_scope,
        r.operating_margin_pct,
        r.net_margin_pct,
        r.revenue_growth_pct,
        c.national_retail_sales,
        c.national_ecommerce_sales,
        c.national_ecommerce_share

    FROM retailer_financials AS r

    INNER JOIN annual_census AS c
        ON r.calendar_year = c.year

    ORDER BY r.company, r.calendar_year;
""")

print("\n--- COMBINED CENSUS AND RETAILER DATA ---")
print(combined_data)

print("\nCombined dataset dimensions:")
print(combined_data.shape)

# validate combined analysis dataset

assert len(combined_data) == 46

assert not combined_data.duplicated(
    subset=["company", "calendar_year"]).any()

print("\n--- COMBINED DATA VALIDATION ---")

print("Dataset dimensions:")
print(combined_data.shape)

print("\nRecords per company:")
print(combined_data.groupby("company").size())

print("\nCalendar year coverage:")
print(
    combined_data.groupby("company")["calendar_year"]
    .agg(["min", "max", "nunique"])
)

# export

combined_data.to_csv(
    project_root / "data" / "cleaned" / "combined_analysis.csv",
    index=False
)

print("\nCombined analytical dataset saved.")

conn.close()