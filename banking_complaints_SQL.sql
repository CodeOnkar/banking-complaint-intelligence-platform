-- ============================================================
-- Banking Complaint Intelligence & Policy Analytics Platform
-- SQL Analytical Queries | CFPB Consumer Complaints Dataset
-- Database: PostgreSQL | Records: 3,093,136 | Period: 2011-2022
-- ============================================================

-- ────────────────────────────────────────────────────────────
-- TABLE CREATION
-- ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS complaints (
    complaint_id            INTEGER PRIMARY KEY,
    date_received           DATE,
    product                 VARCHAR(150),
    sub_product             VARCHAR(150),
    issue                   VARCHAR(200),
    sub_issue               VARCHAR(200),
    narrative               TEXT,
    company_public_response TEXT,
    company                 VARCHAR(200),
    state                   CHAR(2),
    zip_code                VARCHAR(10),
    tags                    VARCHAR(100),
    consumer_consent        VARCHAR(50),
    submitted_via           VARCHAR(50),
    date_sent_to_company    DATE,
    company_response        VARCHAR(100),
    timely_response         CHAR(3),
    consumer_disputed       CHAR(3)
);

-- Index for performance
CREATE INDEX IF NOT EXISTS idx_year        ON complaints (EXTRACT(YEAR FROM date_received));
CREATE INDEX IF NOT EXISTS idx_company     ON complaints (company);
CREATE INDEX IF NOT EXISTS idx_state       ON complaints (state);
CREATE INDEX IF NOT EXISTS idx_product     ON complaints (product);
CREATE INDEX IF NOT EXISTS idx_timely      ON complaints (timely_response);

-- ────────────────────────────────────────────────────────────
-- SECTION 1: DATASET OVERVIEW
-- ────────────────────────────────────────────────────────────

-- 1.1 Total records
SELECT COUNT(*)            AS total_rows,
       COUNT(DISTINCT complaint_id) AS unique_ids,
       MIN(date_received)  AS earliest_date,
       MAX(date_received)  AS latest_date
FROM complaints;

-- 1.2 Missing values per column
SELECT
    SUM(CASE WHEN product   IS NULL THEN 1 ELSE 0 END)   AS product_missing,
    SUM(CASE WHEN sub_product IS NULL THEN 1 ELSE 0 END) AS sub_product_missing,
    SUM(CASE WHEN narrative IS NULL THEN 1 ELSE 0 END)   AS narrative_missing,
    SUM(CASE WHEN state     IS NULL THEN 1 ELSE 0 END)   AS state_missing,
    SUM(CASE WHEN company_response IS NULL THEN 1 ELSE 0 END) AS response_missing,
    SUM(CASE WHEN consumer_disputed IS NULL THEN 1 ELSE 0 END) AS disputed_missing,
    COUNT(*) AS total_rows,
    ROUND(SUM(CASE WHEN narrative IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS narrative_missing_pct
FROM complaints;

-- 1.3 Duplicate check
SELECT complaint_id, COUNT(*) AS occurrences
FROM complaints
GROUP BY complaint_id
HAVING COUNT(*) > 1
ORDER BY occurrences DESC
LIMIT 10;

-- ────────────────────────────────────────────────────────────
-- SECTION 3A: COMPLAINT VOLUME ANALYSIS
-- ────────────────────────────────────────────────────────────

-- 3A.1 Complaints by year with YoY growth (WINDOW FUNCTION)
WITH yearly AS (
    SELECT
        EXTRACT(YEAR FROM date_received)::INT AS year,
        COUNT(*) AS complaint_count
    FROM complaints
    WHERE date_received IS NOT NULL
    GROUP BY 1
    ORDER BY 1
)
SELECT
    year,
    complaint_count,
    LAG(complaint_count) OVER (ORDER BY year)                         AS prev_year_count,
    complaint_count - LAG(complaint_count) OVER (ORDER BY year)       AS yoy_change,
    ROUND(
        (complaint_count - LAG(complaint_count) OVER (ORDER BY year)) * 100.0
        / NULLIF(LAG(complaint_count) OVER (ORDER BY year), 0), 1
    )                                                                  AS yoy_growth_pct,
    ROUND(complaint_count * 100.0 / SUM(complaint_count) OVER (), 2)  AS pct_of_total
FROM yearly;

-- 3A.2 Complaints by month (seasonality)
SELECT
    TO_CHAR(date_received, 'Month') AS month_name,
    EXTRACT(MONTH FROM date_received)::INT AS month_num,
    COUNT(*) AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2) AS pct_of_total
FROM complaints
WHERE date_received IS NOT NULL
GROUP BY 1, 2
ORDER BY 2;

-- 3A.3 Monthly trend with 3-month rolling average
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', date_received) AS month,
        COUNT(*) AS cnt
    FROM complaints
    WHERE date_received IS NOT NULL
    GROUP BY 1
    ORDER BY 1
)
SELECT
    month,
    cnt,
    ROUND(AVG(cnt) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0)
        AS rolling_3mo_avg,
    RANK() OVER (ORDER BY cnt DESC) AS volume_rank
FROM monthly;

-- ────────────────────────────────────────────────────────────
-- SECTION 3B: PRODUCT ANALYSIS
-- ────────────────────────────────────────────────────────────

-- 3B.1 Top 15 products
SELECT
    product,
    COUNT(*)                                                          AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2)   AS pct_of_total,
    RANK() OVER (ORDER BY COUNT(*) DESC)                              AS rank
FROM complaints
GROUP BY product
ORDER BY complaint_count DESC
LIMIT 15;

-- 3B.2 Top 15 sub-products
SELECT
    sub_product,
    COUNT(*)   AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2) AS pct_of_total
FROM complaints
WHERE sub_product IS NOT NULL
GROUP BY sub_product
ORDER BY complaint_count DESC
LIMIT 15;

-- 3B.3 Product trend by year (pivot-style)
SELECT
    EXTRACT(YEAR FROM date_received)::INT AS year,
    SUM(CASE WHEN product ILIKE '%credit reporting%' THEN 1 ELSE 0 END) AS credit_reporting,
    SUM(CASE WHEN product ILIKE '%debt collection%'  THEN 1 ELSE 0 END) AS debt_collection,
    SUM(CASE WHEN product ILIKE '%mortgage%'          THEN 1 ELSE 0 END) AS mortgage,
    SUM(CASE WHEN product ILIKE '%credit card%'       THEN 1 ELSE 0 END) AS credit_card,
    SUM(CASE WHEN product ILIKE '%checking%'          THEN 1 ELSE 0 END) AS checking_savings
FROM complaints
WHERE EXTRACT(YEAR FROM date_received) BETWEEN 2018 AND 2022
GROUP BY 1
ORDER BY 1;

-- ────────────────────────────────────────────────────────────
-- SECTION 3C: ISSUE ANALYSIS
-- ────────────────────────────────────────────────────────────

-- 3C.1 Top 20 issues
SELECT
    issue,
    COUNT(*)   AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2) AS pct_of_total,
    RANK() OVER (ORDER BY COUNT(*) DESC) AS rank
FROM complaints
GROUP BY issue
ORDER BY complaint_count DESC
LIMIT 20;

-- 3C.2 Top 15 sub-issues
SELECT
    sub_issue,
    COUNT(*)   AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2) AS pct_of_total
FROM complaints
WHERE sub_issue IS NOT NULL
GROUP BY sub_issue
ORDER BY complaint_count DESC
LIMIT 15;

-- ────────────────────────────────────────────────────────────
-- SECTION 3D: GEOGRAPHIC ANALYSIS
-- ────────────────────────────────────────────────────────────

-- 3D.1 Top 25 states with ranking
SELECT
    state,
    COUNT(*)  AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints WHERE state IS NOT NULL), 2) AS pct,
    RANK() OVER (ORDER BY COUNT(*) DESC) AS state_rank,
    DENSE_RANK() OVER (ORDER BY COUNT(*) DESC) AS dense_rank
FROM complaints
WHERE state IS NOT NULL
GROUP BY state
ORDER BY complaint_count DESC
LIMIT 25;

-- 3D.2 State + product cross-analysis
SELECT
    state,
    product,
    COUNT(*) AS count,
    RANK() OVER (PARTITION BY state ORDER BY COUNT(*) DESC) AS product_rank_within_state
FROM complaints
WHERE state IS NOT NULL
GROUP BY state, product
QUALIFY RANK() OVER (PARTITION BY state ORDER BY COUNT(*) DESC) <= 3  -- top 3 products per state
ORDER BY state, product_rank_within_state;

-- ────────────────────────────────────────────────────────────
-- SECTION 3E: COMPANY ANALYSIS
-- ────────────────────────────────────────────────────────────

-- 3E.1 Top 25 companies
SELECT
    company,
    COUNT(*)  AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2) AS pct_of_total,
    NTILE(10) OVER (ORDER BY COUNT(*) DESC) AS decile  -- top 10% companies
FROM complaints
GROUP BY company
ORDER BY complaint_count DESC
LIMIT 25;

-- ────────────────────────────────────────────────────────────
-- SECTION 3F: CHANNEL ANALYSIS
-- ────────────────────────────────────────────────────────────

-- 3F.1 Submission channel distribution
SELECT
    submitted_via,
    COUNT(*)  AS complaint_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2) AS pct_of_total
FROM complaints
GROUP BY submitted_via
ORDER BY complaint_count DESC;

-- ────────────────────────────────────────────────────────────
-- SECTION 4: SERVICE QUALITY ANALYSIS
-- ────────────────────────────────────────────────────────────

-- 4.1 Overall service KPIs
SELECT
    COUNT(*)                                                                 AS total_complaints,
    SUM(CASE WHEN timely_response = 'Yes' THEN 1 ELSE 0 END)                AS timely_yes,
    ROUND(SUM(CASE WHEN timely_response = 'Yes' THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2)                                                     AS timely_response_rate,
    SUM(CASE WHEN consumer_disputed = 'Yes' THEN 1 ELSE 0 END)              AS disputes,
    COUNT(CASE WHEN consumer_disputed IS NOT NULL THEN 1 END)                AS dispute_eligible,
    ROUND(SUM(CASE WHEN consumer_disputed = 'Yes' THEN 1 ELSE 0 END) * 100.0
          / NULLIF(COUNT(CASE WHEN consumer_disputed IS NOT NULL THEN 1 END), 0), 2)
                                                                             AS dispute_rate,
    SUM(CASE WHEN company_response = 'Closed with monetary relief' THEN 1 ELSE 0 END) AS monetary_relief,
    ROUND(SUM(CASE WHEN company_response = 'Closed with monetary relief' THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2)                                                     AS monetary_rate
FROM complaints;

-- 4.2 Company performance matrix (Top 20 by volume)
WITH company_stats AS (
    SELECT
        company,
        COUNT(*)                                                                    AS volume,
        ROUND(SUM(CASE WHEN timely_response = 'Yes' THEN 1 ELSE 0 END) * 100.0
              / COUNT(*), 2)                                                        AS timely_rate,
        ROUND(SUM(CASE WHEN consumer_disputed = 'Yes' THEN 1 ELSE 0 END) * 100.0
              / NULLIF(COUNT(CASE WHEN consumer_disputed IS NOT NULL THEN 1 END),0), 2) AS dispute_rate,
        ROUND(SUM(CASE WHEN company_response = 'Closed with monetary relief' THEN 1 ELSE 0 END) * 100.0
              / COUNT(*), 2)                                                        AS monetary_rate
    FROM complaints
    GROUP BY company
    HAVING COUNT(*) >= 10000  -- only companies with 10K+ complaints
)
SELECT
    company,
    volume,
    timely_rate,
    dispute_rate,
    monetary_rate,
    RANK() OVER (ORDER BY timely_rate DESC)  AS timely_rank,
    RANK() OVER (ORDER BY dispute_rate ASC)  AS dispute_rank,   -- lower dispute = better
    -- Risk score: higher = worse
    ROUND((100 - timely_rate) * 0.4 + dispute_rate * 0.4 + (100 - monetary_rate) * 0.2, 2)
                                             AS risk_score
FROM company_stats
ORDER BY volume DESC
LIMIT 20;

-- 4.3 Company response type distribution
SELECT
    company_response,
    COUNT(*)  AS count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM complaints), 2) AS pct_of_total
FROM complaints
WHERE company_response IS NOT NULL
GROUP BY company_response
ORDER BY count DESC;

-- 4.4 Best performing companies (timely rate 100%, dispute rate < 5%)
SELECT company, COUNT(*) AS volume,
       ROUND(AVG(CASE WHEN timely_response = 'Yes' THEN 1.0 ELSE 0.0 END)*100, 2) AS timely_pct,
       ROUND(AVG(CASE WHEN consumer_disputed = 'Yes' THEN 1.0 ELSE 0.0 END)*100, 2) AS dispute_pct
FROM complaints
GROUP BY company
HAVING COUNT(*) >= 5000
   AND AVG(CASE WHEN timely_response = 'Yes' THEN 1.0 ELSE 0.0 END) = 1.0
ORDER BY volume DESC;

-- 4.5 Worst performing companies (timely rate < 98%)
SELECT company, COUNT(*) AS volume,
       ROUND(AVG(CASE WHEN timely_response = 'Yes' THEN 1.0 ELSE 0.0 END)*100, 2) AS timely_pct
FROM complaints
GROUP BY company
HAVING COUNT(*) >= 5000
   AND AVG(CASE WHEN timely_response = 'Yes' THEN 1.0 ELSE 0.0 END) < 0.98
ORDER BY timely_pct ASC;

-- ────────────────────────────────────────────────────────────
-- ADVANCED ANALYTICS
-- ────────────────────────────────────────────────────────────

-- A1 Cumulative complaints over time (running total)
SELECT
    date_received,
    COUNT(*)                                         AS daily_count,
    SUM(COUNT(*)) OVER (ORDER BY date_received)      AS cumulative_total
FROM complaints
GROUP BY date_received
ORDER BY date_received;

-- A2 Percentile ranking of companies
SELECT
    company,
    COUNT(*) AS complaint_count,
    PERCENT_RANK() OVER (ORDER BY COUNT(*)) AS percentile_rank,
    NTILE(100)      OVER (ORDER BY COUNT(*)) AS percentile
FROM complaints
GROUP BY company
ORDER BY complaint_count DESC
LIMIT 25;

-- A3 State + year heatmap data
SELECT
    state,
    EXTRACT(YEAR FROM date_received)::INT AS year,
    COUNT(*) AS complaint_count
FROM complaints
WHERE state IS NOT NULL
  AND EXTRACT(YEAR FROM date_received) BETWEEN 2018 AND 2022
GROUP BY state, year
ORDER BY state, year;

-- A4 COVID-19 impact: Compare 2019 vs 2020 by product
WITH yearly_prod AS (
    SELECT
        product,
        SUM(CASE WHEN EXTRACT(YEAR FROM date_received) = 2019 THEN 1 ELSE 0 END) AS y2019,
        SUM(CASE WHEN EXTRACT(YEAR FROM date_received) = 2020 THEN 1 ELSE 0 END) AS y2020
    FROM complaints
    GROUP BY product
)
SELECT
    product,
    y2019,
    y2020,
    y2020 - y2019                                     AS absolute_change,
    ROUND((y2020 - y2019) * 100.0 / NULLIF(y2019, 0), 1) AS pct_change
FROM yearly_prod
WHERE y2019 > 0
ORDER BY pct_change DESC;

-- A5 Issue severity scoring (frequency + dispute rate)
SELECT
    issue,
    COUNT(*) AS volume,
    ROUND(AVG(CASE WHEN consumer_disputed = 'Yes' THEN 1.0 ELSE 0.0 END)*100, 2) AS dispute_rate,
    -- Composite severity = volume rank + dispute rank
    RANK() OVER (ORDER BY COUNT(*) DESC) AS volume_rank,
    RANK() OVER (ORDER BY AVG(CASE WHEN consumer_disputed = 'Yes' THEN 1.0 ELSE 0.0 END) DESC)
                                          AS dispute_rank
FROM complaints
WHERE consumer_disputed IS NOT NULL
GROUP BY issue
ORDER BY volume DESC
LIMIT 20;

-- A6 Credit reporting complaints growth (policy evidence)
SELECT
    EXTRACT(YEAR FROM date_received)::INT AS year,
    COUNT(*) AS credit_reporting_complaints,
    LAG(COUNT(*)) OVER (ORDER BY EXTRACT(YEAR FROM date_received)) AS prev_year,
    ROUND((COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY EXTRACT(YEAR FROM date_received)))
          * 100.0 / NULLIF(LAG(COUNT(*)) OVER (ORDER BY EXTRACT(YEAR FROM date_received)), 0), 1)
    AS yoy_growth_pct
FROM complaints
WHERE product ILIKE '%credit reporting%'
  AND EXTRACT(YEAR FROM date_received) BETWEEN 2018 AND 2022
GROUP BY 1
ORDER BY 1;
