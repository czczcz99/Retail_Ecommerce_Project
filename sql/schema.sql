-- Remove existing tables in dependency order

DROP TABLE IF EXISTS retailer_strategies;
DROP TABLE IF EXISTS retailer_financials;
DROP TABLE IF EXISTS census_ecommerce;


-- Census e-commerce table

CREATE TABLE census_ecommerce (
    quarter TEXT NOT NULL PRIMARY KEY,
    total_retail_sales INTEGER NOT NULL,
    ecommerce_sales INTEGER NOT NULL,
    ecommerce_share REAL NOT NULL,
    total_retail_qoq_change REAL NOT NULL,
    ecommerce_qoq_change REAL NOT NULL,
    total_retail_yoy_change REAL NOT NULL,
    ecommerce_yoy_change REAL NOT NULL,
    year INTEGER NOT NULL,

    CHECK (year BETWEEN 2010 AND 2025),
    CHECK (total_retail_sales > 0),
    CHECK (ecommerce_sales > 0),
    CHECK (ecommerce_sales <= total_retail_sales),
    CHECK (ecommerce_share BETWEEN 0 AND 100)
);


-- Retailer financial table

CREATE TABLE retailer_financials (
    company TEXT NOT NULL,
    fiscal_year INTEGER NOT NULL,
    revenue_millions_usd REAL NOT NULL,
    operating_income_millions_usd REAL NOT NULL,
    net_income_millions_usd REAL NOT NULL,
    online_sales_millions_usd REAL,
    online_sales_scope TEXT,
    fiscal_year_end TEXT NOT NULL,
    calendar_year INTEGER NOT NULL,
    operating_margin_pct REAL NOT NULL,
    net_margin_pct REAL NOT NULL,
    revenue_growth_pct REAL,

    PRIMARY KEY (company, fiscal_year),

    CHECK (company IN ('Walmart', 'Target', 'Best Buy')),
    CHECK (fiscal_year BETWEEN 2010 AND 2025),
    CHECK (revenue_millions_usd > 0),
    CHECK (online_sales_millions_usd >= 0),
    CHECK (online_sales_scope IN ('US', 'Global')),

    CHECK (
        (online_sales_millions_usd IS NULL
         AND online_sales_scope IS NULL)
        OR
        (online_sales_millions_usd IS NOT NULL
         AND online_sales_scope IS NOT NULL)
    )
);


-- Retailer strategy table

CREATE TABLE retailer_strategies (
    strategy_id INTEGER PRIMARY KEY,
    company TEXT NOT NULL,
    fiscal_year INTEGER NOT NULL,
    strategy_category TEXT NOT NULL,
    strategy_description TEXT NOT NULL,
    report_filename TEXT NOT NULL,
    page_number INTEGER NOT NULL,
    source_url TEXT NOT NULL,

    FOREIGN KEY (company, fiscal_year)
        REFERENCES retailer_financials (company, fiscal_year),

    UNIQUE (
        company,
        fiscal_year,
        strategy_category,
        strategy_description
    ),

    CHECK (fiscal_year BETWEEN 2010 AND 2025),
    CHECK (page_number > 0),

    CHECK (strategy_category IN (
        'Digital infrastructure',
        'Digital marketplace',
        'Fulfillment',
        'Omnichannel retail',
        'Membership programs',
        'Acquisitions',
        'Supply chain',
        'Store optimization'
    ))
);