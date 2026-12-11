-- 1. Strategy category frequency

SELECT
    strategy_category,
    COUNT(*) AS strategy_count
FROM retailer_strategies
GROUP BY strategy_category
ORDER BY strategy_count DESC;


-- 2. Strategy categories by retailer

SELECT
    company,
    strategy_category,
    COUNT(*) AS strategy_count
FROM retailer_strategies
GROUP BY company, strategy_category
ORDER BY company, strategy_count DESC;


-- 3. Retailer strategy timeline

SELECT
    company,
    fiscal_year,
    strategy_category,
    strategy_description
FROM retailer_strategies
ORDER BY fiscal_year, company;


-- 4. Strategies across historical periods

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
ORDER BY company, MIN(fiscal_year);


-- 5. Integrate strategies and financial performance

SELECT
    s.company,
    s.fiscal_year,
    s.strategy_category,
    s.strategy_description,
    r.revenue_millions_usd,
    r.online_sales_millions_usd,
    r.operating_margin_pct,
    r.net_margin_pct,
    r.revenue_growth_pct
FROM retailer_strategies AS s
LEFT JOIN retailer_financials AS r
    ON s.company = r.company
    AND s.fiscal_year = r.fiscal_year
ORDER BY s.company, s.fiscal_year;


-- 6. Strategy source documentation

SELECT
    company,
    fiscal_year,
    strategy_category,
    strategy_description,
    report_filename,
    page_number,
    source_url
FROM retailer_strategies
ORDER BY company, fiscal_year;