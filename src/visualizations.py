import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# directories
project_root = Path(__file__).resolve().parent.parent
cleaned_dir = project_root / "data" / "cleaned"
visualizations_dir = project_root / "visualizations"

visualizations_dir.mkdir(parents=True, exist_ok=True)

# load cleaned datasets
census = pd.read_csv(
    cleaned_dir / "census_ecommerce_adjusted.csv"
)

retailers = pd.read_csv(
    cleaned_dir / "retailer_financials.csv"
)

combined = pd.read_csv(
    cleaned_dir / "combined_analysis.csv"
)

sns.set_theme(style="whitegrid")

# quarterly census data by year
annual_census = census.groupby("year", as_index=False)[
    ["total_retail_sales", "ecommerce_sales"]
].sum()

annual_census["ecommerce_share_pct"] = (
    annual_census["ecommerce_sales"]
    / annual_census["total_retail_sales"] * 100
)

# VISUALIZATION 1: NATIONAL E-COMMERCE SHARE

plt.figure(figsize=(10, 6))

sns.lineplot(
    data=annual_census,
    x="year",
    y="ecommerce_share_pct",
    marker="o"
)

plt.title("U.S. E-Commerce Share of Retail Sales (2010–2025)")
plt.xlabel("Year")
plt.ylabel("E-Commerce Share (%)")
plt.xticks(range(2010, 2026), rotation=45)
plt.tight_layout()

plt.savefig(
    visualizations_dir / "national_ecommerce_share.png",
    dpi=300
)

# plt.show()
plt.close()

# VISUALIZATION 2: NATIONAL E-COMMERCE GROWTH

annual_census["ecommerce_growth_pct"] = (
    annual_census["ecommerce_sales"].pct_change() * 100
)

plt.figure(figsize=(10, 6))

sns.barplot(
    data=annual_census.dropna(subset=["ecommerce_growth_pct"]),
    x="year",
    y="ecommerce_growth_pct",
    color="steelblue"
)

plt.title("Annual U.S. E-Commerce Sales Growth")
plt.xlabel("Year")
plt.ylabel("Annual Growth (%)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    visualizations_dir / "national_ecommerce_growth.png",
    dpi=300
)

# plt.show()
plt.close()

# VISUALIZATION 3: RETAILER REVENUE TRENDS

retailers["revenue_billions_usd"] = (
    retailers["revenue_millions_usd"] / 1000
)

plt.figure(figsize=(10, 6))

sns.lineplot(
    data=retailers,
    x="fiscal_year",
    y="revenue_billions_usd",
    hue="company",
    marker="o"
)

plt.title("Annual Revenue by Retailer (2010–2025)")
plt.xlabel("Fiscal Year")
plt.ylabel("Revenue (Billions USD)")
plt.xticks(range(2010, 2026), rotation=45)
plt.legend(title="Retailer")
plt.tight_layout()

plt.savefig(
    visualizations_dir / "retailer_revenue.png",
    dpi=300
)

# plt.show()
plt.close()

# VISUALIZATION 4: INDEXED RETAILER REVENUE

retailers = retailers.sort_values(
    ["company", "fiscal_year"]
)

retailers["revenue_index"] = (
    retailers["revenue_millions_usd"]
    / retailers.groupby("company")[
        "revenue_millions_usd"
    ].transform("first") * 100
)

plt.figure(figsize=(10, 6))

sns.lineplot(
    data=retailers,
    x="fiscal_year",
    y="revenue_index",
    hue="company",
    marker="o"
)

plt.axhline(100, color="gray", linestyle="--")

plt.title("Relative Retailer Revenue Growth (2010 = 100)")
plt.xlabel("Fiscal Year")
plt.ylabel("Revenue Index")
plt.xticks(range(2010, 2026), rotation=45)
plt.legend(title="Retailer")
plt.tight_layout()

plt.savefig(
    visualizations_dir / "retailer_revenue_index.png",
    dpi=300
)

# plt.show()
plt.close()

# VISUALIZATION 5: RETAILER ONLINE SALES

online_sales = retailers.dropna(
    subset=["online_sales_millions_usd"]
).copy()

online_sales["online_sales_billions_usd"] = (
    online_sales["online_sales_millions_usd"] / 1000
)

online_sales["retailer_scope"] = (
    online_sales["company"]
    + " (" + online_sales["online_sales_scope"] + ")"
)

plt.figure(figsize=(10, 6))

sns.lineplot(
    data=online_sales,
    x="fiscal_year",
    y="online_sales_billions_usd",
    hue="retailer_scope",
    marker="o"
)

plt.title("Annual Online Sales by Retailer")
plt.xlabel("Fiscal Year")
plt.ylabel("Online Sales (Billions USD)")
plt.xticks(range(2010, 2026), rotation=45)
plt.legend(title="Retailer and Geographic Scope")
plt.tight_layout()

plt.savefig(
    visualizations_dir / "retailer_online_sales.png",
    dpi=300
)

# plt.show()
plt.close()

# VISUALIZATION 6: OPERATING PROFIT MARGINS

plt.figure(figsize=(10, 6))

sns.lineplot(
    data=retailers,
    x="fiscal_year",
    y="operating_margin_pct",
    hue="company",
    marker="o"
)

plt.title("Retailer Operating Profit Margins (2010–2025)")
plt.xlabel("Fiscal Year")
plt.ylabel("Operating Margin (%)")
plt.xticks(range(2010, 2026), rotation=45)
plt.legend(title="Retailer")
plt.tight_layout()

plt.savefig(
    visualizations_dir / "retailer_operating_margins.png",
    dpi=300
)

# plt.show()
plt.close()

# VISUALIZATION 7: NET PROFIT MARGINS

plt.figure(figsize=(10, 6))

sns.lineplot(
    data=retailers,
    x="fiscal_year",
    y="net_margin_pct",
    hue="company",
    marker="o"
)

plt.axhline(0, color="gray", linestyle="--")

plt.title("Retailer Net Profit Margins (2010–2025)")
plt.xlabel("Fiscal Year")
plt.ylabel("Net Profit Margin (%)")
plt.xticks(range(2010, 2026), rotation=45)
plt.legend(title="Retailer")
plt.tight_layout()

plt.savefig(
    visualizations_dir / "retailer_net_margins.png",
    dpi=300
)

# plt.show()
plt.close()

print("\nAll visualizations generated.")