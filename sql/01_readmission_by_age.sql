-- 30-day readmission rate by age band
SELECT age,
       COUNT(*)                              AS encounters,
       CAST(SUM(readmit_30) AS BIGINT)       AS readmits_30,
       ROUND(100.0 * AVG(readmit_30), 1)     AS readmit_pct
FROM diabetes_clean
GROUP BY age
ORDER BY age;
