# Database Schema

## Overview

The project uses SQLite to store and integrate national e-commerce
data, retailer financial information, and retailer adaptation strategies.

Database: `data/database/retail_ecommerce.db`

## Tables

| Table | Description | Records | Primary Key |
|---|---|---:|---|
| census_ecommerce | Quarterly U.S. retail and e-commerce data | 64 | quarter |
| retailer_financials | Annual retailer financial performance | 48 | company, fiscal_year |
| retailer_strategies | Documented retailer adaptation strategies | 30 | strategy_id |

Detailed column definitions, data types, and constraints are
provided in `sql/schema.sql`.

## Relationships

- `retailer_financials` has a one-to-many relationship with
  `retailer_strategies` through the composite foreign key
  `(company, fiscal_year)`.
- `census_ecommerce` is aggregated annually and joined with
  `retailer_financials` using `year` and `calendar_year`.
  This is an analytical join, not an enforced foreign key.

## Data Integrity

The database uses PRIMARY KEY, FOREIGN KEY, NOT NULL, UNIQUE,
and CHECK constraints to maintain data integrity.

Missing online sales, online sales scope, and revenue growth
values are permitted where appropriate.

Database structure, record counts, and integrity are verified
through `src/data_validation.py`.

## Database Setup

To rebuild the database from the cleaned datasets:

    python src/database_setup.py

To execute the complete project:

    python main.py

## Python Integration

Python's sqlite3 and pandas libraries are used to execute SQL
queries and retrieve analytical results.

Queries include filtering, aggregation, joins, common table
expressions, and window functions.

## Representative SQL Queries

- `analysis_queries.sql`: national e-commerce trends, retailer
  financial performance, profitability, growth, and dataset integration.
- `strategy_queries.sql`: strategy frequencies, historical comparisons,
  financial integration, and source documentation.

The operational queries are implemented in `src/data_analysis.py`
and `src/strategy_analysis.py` and executed through the project pipeline.

The standalone SQL files provide representative queries for
independent database exploration.
