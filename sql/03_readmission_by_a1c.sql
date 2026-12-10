-- 30-day readmission by HbA1c result. 'None' means the test was not performed,
-- which is a real category here, not missing data.
SELECT a1cresult                             AS a1c_result,
       COUNT(*)                              AS encounters,
       ROUND(100.0 * AVG(readmit_30), 1)     AS readmit_pct,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_of_encounters_pct
FROM diabetes_clean
GROUP BY a1cresult
ORDER BY readmit_pct DESC;
