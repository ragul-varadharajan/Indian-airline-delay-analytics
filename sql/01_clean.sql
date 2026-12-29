-- Cleans the DGCA report card (long format) into analysis tables. Window: 2019 onwards.
DROP VIEW IF EXISTS monthly;
CREATE VIEW monthly AS
SELECT period || '-01' AS month, section, measure, NULLIF(airline,'') AS airline,
       NULLIF(airport,'') AS airport, NULLIF(category,'') AS category, CAST(value AS REAL) AS value
FROM raw_report_card
WHERE length(period) = 7 AND substr(period,6,1) <> 'Q'     -- drop yearly and quarterly rows
  AND period >= '2019-01' AND value IS NOT NULL AND value <> '';

DROP TABLE IF EXISTS airline_month;   -- one row per airline per month
CREATE TABLE airline_month AS
SELECT m.month, COALESCE(a.name, m.airline) AS airline,
       MAX(CASE WHEN measure='otp' THEN value END)                             AS otp_pct,
       MAX(CASE WHEN measure='cancellation-rate' THEN value END)               AS cancel_pct,
       MAX(CASE WHEN measure='complaints-per-10000-passengers' THEN value END) AS complaints_per_10k,
       MAX(CASE WHEN measure='market-share' THEN value END)                    AS market_share_pct
FROM monthly m LEFT JOIN raw_airlines a ON a.id = m.airline
WHERE m.airline IS NOT NULL AND m.airport IS NULL
  AND measure IN ('otp','cancellation-rate','complaints-per-10000-passengers','market-share')
GROUP BY 1, 2;

DROP TABLE IF EXISTS airport_month;   -- on-time performance by airline at each reported airport
CREATE TABLE airport_month AS
SELECT m.month, m.airport, COALESCE(a.name, m.airline) AS airline, m.value AS otp_pct
FROM monthly m LEFT JOIN raw_airlines a ON a.id = m.airline
WHERE measure='otp' AND m.airline IS NOT NULL AND m.airport IS NOT NULL;

DROP TABLE IF EXISTS delay_reason;    -- share of delays by cause, all airlines
CREATE TABLE delay_reason AS
SELECT month, category AS reason, value AS share_pct
FROM monthly WHERE measure='delay-reason-share';
