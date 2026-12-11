from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# directories
base_dir = Path(__file__).resolve().parent.parent
cleaned_dir = base_dir / "data" / "cleaned"
visualizations_dir = base_dir / "visualizations"

visualizations_dir.mkdir(parents=True, exist_ok=True)

# load data
combined = pd.read_csv(
    cleaned_dir / "combined_analysis.csv"
)

census = pd.read_csv(
    cleaned_dir / "census_ecommerce_adjusted.csv"
)

sns.set_theme(style="whitegrid")

companies = sorted(combined["company"].unique())

# CORRELATION ANALYSIS

correlation_columns = [
    "national_ecommerce_share",
    "revenue_millions_usd",
    "online_sales_millions_usd",
    "operating_margin_pct",
    "net_margin_pct",
    "revenue_growth_pct"
]

for company in companies:

    company_data = combined[
        combined["company"] == company
    ]

    correlation_matrix = company_data[
        correlation_columns
    ].corr(method="pearson", min_periods=5)

    print(f"\n--- {company.upper()} CORRELATION MATRIX ---")
    print(correlation_matrix.round(3))

    # correlation heatmap
    plt.figure(figsize=(12, 8))

    sns.heatmap(
        correlation_matrix,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        vmin=-1,
        vmax=1,
        center=0
    )

    plt.title(f"{company} Financial Correlation Matrix")
    plt.tight_layout()

    filename = company.lower().replace(" ", "_")

    plt.savefig(
        visualizations_dir / f"{filename}_correlation.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

# NATIONAL E-COMMERCE GROWTH

national_growth = (
    census.groupby("year", as_index=False)["ecommerce_sales"]
    .sum()
    .sort_values("year")
)

national_growth = national_growth.rename(
    columns={
        "year": "calendar_year",
        "ecommerce_sales": "national_ecommerce_sales"
    }
)

national_growth["national_ecommerce_growth_pct"] = (
    national_growth["national_ecommerce_sales"]
    .pct_change(fill_method=None) * 100
)

# merge using aligned calendar years
growth_data = combined.merge(
    national_growth[
        [
            "calendar_year",
            "national_ecommerce_growth_pct"
        ]
    ],
    on="calendar_year",
    how="left",
    validate="many_to_one"
)

# GROWTH RATE CORRELATION

print("\n--- GROWTH RATE CORRELATIONS ---")

for company in companies:

    company_data = growth_data[
        growth_data["company"] == company
    ].dropna(
        subset=[
            "national_ecommerce_growth_pct",
            "revenue_growth_pct"
        ]
    )

    correlation = company_data[
        "national_ecommerce_growth_pct"
    ].corr(
        company_data["revenue_growth_pct"]
    )

    print(f"\nCompany: {company}")
    print(f"Observations: {len(company_data)}")
    print(f"Pearson correlation: {correlation:.4f}")

# GROWTH RATE SCATTER PLOT

plot_data = growth_data.dropna(
    subset=[
        "national_ecommerce_growth_pct",
        "revenue_growth_pct"
    ]
)

plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=plot_data,
    x="national_ecommerce_growth_pct",
    y="revenue_growth_pct",
    hue="company",
    style="company",
    s=90
)

plt.axhline(0, color="gray", linestyle="--")

plt.title(
    "National E-Commerce Growth vs. Retailer Revenue Growth"
)

plt.xlabel("National E-Commerce Growth (%)")
plt.ylabel("Retailer Revenue Growth (%)")

plt.tight_layout()

plt.savefig(
    visualizations_dir / "growth_rate_correlation.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nCorrelation analysis completed.")
print("Correlation visualizations saved.")