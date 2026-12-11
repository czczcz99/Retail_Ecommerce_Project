import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# directories
project_root = Path(__file__).resolve().parent.parent
cleaned_dir = project_root / "data" / "cleaned"
database_path = (
    project_root / "data" / "database" / "retail_ecommerce.db"
)
visualizations_dir = project_root / "visualizations"

# connect to SQLite database
conn = sqlite3.connect(database_path)

def q(sql, params=()):
    return pd.read_sql_query(sql, conn, params=params)

# QUERY 1: STRATEGY CATEGORY FREQUENCY

strategy_frequency = q("""
    SELECT
        strategy_category,
        COUNT(*) AS strategy_count
    FROM retailer_strategies
    GROUP BY strategy_category
    ORDER BY strategy_count DESC;
""")

print("\n--- STRATEGY CATEGORY FREQUENCY ---")
print(strategy_frequency.to_string(index=False))

# QUERY 2: STRATEGIES BY RETAILER

company_strategies = q("""
    SELECT
        company,
        strategy_category,
        COUNT(*) AS strategy_count
    FROM retailer_strategies
    GROUP BY company, strategy_category
    ORDER BY company, strategy_count DESC;
""")

print("\n--- STRATEGIES BY RETAILER ---")
print(company_strategies.to_string(index=False))

# QUERY 3: STRATEGIES OVER TIME

strategy_timeline = q("""
    SELECT
        fiscal_year,
        company,
        strategy_category,
        strategy_description
    FROM retailer_strategies
    ORDER BY fiscal_year, company;
""")

print("\n--- RETAILER STRATEGY TIMELINE ---")
print(strategy_timeline.to_string(index=False))

# QUERY 4: STRATEGIES BY TIME PERIOD

period_strategies = q("""
    SELECT
        company,
        CASE
            WHEN fiscal_year <= 2015 THEN '2010-2015'
            WHEN fiscal_year <= 2019 THEN '2016-2019'
            WHEN fiscal_year <= 2022 THEN '2020-2022'
            ELSE '2023-2025'
        END AS period,
        COUNT(*) AS strategy_count
    FROM retailer_strategies
    GROUP BY company, period
    ORDER BY company, period;
""")

print("\n--- STRATEGIES BY TIME PERIOD ---")
print(period_strategies.to_string(index=False))

# QUERY 5: STRATEGIES AND FINANCIAL PERFORMANCE

strategy_financials = q("""
    SELECT
        s.company,
        s.fiscal_year,
        s.strategy_category,
        s.strategy_description,
        f.revenue_millions_usd,
        f.online_sales_millions_usd,
        f.online_sales_scope,
        ROUND(f.operating_margin_pct, 2) AS operating_margin,
        ROUND(f.revenue_growth_pct, 2) AS revenue_growth
    FROM retailer_strategies AS s
    LEFT JOIN retailer_financials AS f
        ON s.company = f.company
        AND s.fiscal_year = f.fiscal_year
    ORDER BY s.company, s.fiscal_year;
""")

print("\n--- STRATEGIES AND FINANCIAL PERFORMANCE ---")
print(strategy_financials.to_string(index=False))

# export
strategy_financials.to_csv(
    cleaned_dir / "strategy_financial_analysis.csv",
    index=False
)

strategy_frequency.to_csv(
    cleaned_dir / "strategy_category_summary.csv",
    index=False
)

conn.close()


# STRATEGY CATEGORY FREQUENCY VISUALIZATION

sns.set_theme(style="whitegrid")

plt.figure(figsize=(11, 6))

sns.barplot(
    data=strategy_frequency,
    x="strategy_count",
    y="strategy_category",
    color="steelblue"
)

plt.title("Frequency of Documented Retailer Strategies")
plt.xlabel("Number of Documented Observations")
plt.ylabel("Strategy Category")
plt.tight_layout()

plt.savefig(
    visualizations_dir / "strategy_frequency.png",
    dpi=300
)

plt.close()

# RETAILER STRATEGY COMPARISON

strategy_matrix = company_strategies.pivot_table(
    index="strategy_category",
    columns="company",
    values="strategy_count",
    aggfunc="sum",
    fill_value=0
).astype(int)

plt.figure(figsize=(10, 7))

sns.heatmap(
    strategy_matrix,
    annot=True,
    fmt="d",
    cmap="Blues",
    vmin=0
)

plt.title("Documented Adaptation Strategies by Retailer")
plt.xlabel("Retailer")
plt.ylabel("Strategy Category")
plt.tight_layout()

plt.savefig(
    visualizations_dir / "retailer_strategy_comparison.png",
    dpi=300
)

plt.close()

# STRATEGY TIMELINE VISUALIZATION

plt.figure(figsize=(12, 6))

sns.scatterplot(
    data=strategy_timeline,
    x="fiscal_year",
    y="company",
    hue="strategy_category",
    s=100,
    alpha=0.7
)

plt.title("Timeline of Documented Retailer Adaptation")
plt.xlabel("Fiscal Year")
plt.ylabel("Retailer")
plt.xticks(range(2010, 2026), rotation=45)

plt.legend(
    title="Strategy Category",
    bbox_to_anchor=(1.05, 1),
    loc="upper left"
)

plt.tight_layout()

plt.savefig(
    visualizations_dir / "retailer_strategy_timeline.png",
    dpi=300
)

plt.close()

print("\nRetailer strategy analysis completed.")