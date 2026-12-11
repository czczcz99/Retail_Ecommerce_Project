# Retail E-Commerce Analysis (2010–2025)

# Author: Charlie Zhan

## Project Overview

This project examines how traditional retailers have adapted to
the growth of e-commerce between 2010 and 2025, focusing on
Walmart, Target, and Best Buy.

The project combines national e-commerce trends, retailer financial
performance, and documented business strategies to evaluate
retailer adaptation.

## Research Question

How have traditional retailers adapted to the increase in online shopping?

## Data Sources

- [U.S. Census Bureau](https://www.census.gov/retail/eCommerce.html)
- [Walmart Annual Reports](https://stock.walmart.com/financial-information/annual-reports)
- [Target Annual Reports](https://corporate.target.com/investors/annual/annual-reports-and-archive)
- [Best Buy SEC Filings](https://investors.bestbuy.com/financials/sec-filings/)

Source links and detailed references are available in `data/sources/`.

## Datasets

| Dataset | Records |
|---|---:|
| Quarterly national e-commerce data | 64 |
| Annual retailer financial data | 48 |
| Combined analytical data | 46 |
| Retailer strategy observations | 30 |
| Retailer financial source references | 80 |

## Project Structure

```text
Retail_Ecommerce_Project/
├── data/
│   ├── raw/
│   ├── cleaned/
│   ├── database/
│   └── sources/
├── src/
├── sql/
│   ├── schema.sql
│   ├── schema.md
│   ├── analysis_queries.sql
│   └── strategy_queries.sql
├── visualizations/
├── reports/
├── main.py
├── requirements.txt
└── README.md
```

## Technologies

- Python
- pandas
- NumPy
- SQLite
- Matplotlib
- Seaborn
- scikit-learn

## Installation and Execution

Run the following commands from the project root.

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment (Windows PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Execute the complete project:

```powershell
python main.py
```

The pipeline automatically performs data cleaning, database creation,
data validation, statistical analysis, regression, forecasting,
strategy analysis, and visualization generation.

## Database

The project uses SQLite to store and integrate the datasets.

Database location: `data/database/retail_ecommerce.db`

To rebuild the database independently from the cleaned datasets:

```powershell
python src/database_setup.py
```

The `sql/` directory contains the database schema, relationship
documentation, and representative analytical queries.

The database can be accessed using Python's sqlite3 module or
DB Browser for SQLite. No external server or credentials are required.

## Analysis

- National e-commerce growth and market share
- Retailer revenue, profitability, and online sales
- Historical and pandemic-era comparisons
- Pearson correlation analysis
- Linear regression and baseline comparisons
- National e-commerce forecasting through 2030
- Retailer adaptation strategy analysis

## Data Validation

The project performs 53 validation checks covering data quality,
record counts, calculated values, source documentation,
database structure, and relational integrity.

To run validation independently:

```powershell
python src/data_validation.py
```

## Outputs

- Cleaned datasets and analytical results: `data/cleaned/`
- SQLite database: `data/database/`
- Generated figures: `visualizations/`
- Project report: `reports/`

## Limitations

Retailer fiscal years and online sales reporting methods differ.
Some online sales figures are estimated or unavailable.
Regression results identify statistical relationships rather
than causal effects.

Detailed methodology, findings, model evaluation, and limitations
are discussed in the final project report.
