SELECT airline, COUNT(otp_pct) months, ROUND(AVG(otp_pct),1) avg_otp, ROUND(AVG(cancel_pct),2) avg_cancel
FROM airline_month WHERE month >= '2025-11-01' GROUP BY 1 HAVING months >= 6 ORDER BY avg_otp DESC;
SELECT airport, ROUND(AVG(otp_pct),1) avg_otp, COUNT(DISTINCT month) months
FROM airport_month WHERE month >= '2025-11-01' GROUP BY 1 ORDER BY avg_otp;
SELECT reason, ROUND(AVG(share_pct),1) avg_share FROM delay_reason WHERE month >= '2025-11-01' GROUP BY 1 ORDER BY 2 DESC;
SELECT substr(month,6,2) calendar_month, ROUND(AVG(otp_pct),1) avg_otp FROM airline_month
WHERE month >= '2022-01-01' AND otp_pct IS NOT NULL GROUP BY 1 ORDER BY 1;
