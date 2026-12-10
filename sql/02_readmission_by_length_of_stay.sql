-- 30-day readmission rate by length of stay (time_in_hospital is 1-14 days)
SELECT CASE
         WHEN time_in_hospital <= 2  THEN '01-02 days'
         WHEN time_in_hospital <= 4  THEN '03-04 days'
         WHEN time_in_hospital <= 7  THEN '05-07 days'
         WHEN time_in_hospital <= 10 THEN '08-10 days'
         ELSE '11-14 days'
       END                                   AS length_of_stay,
       COUNT(*)                              AS encounters,
       ROUND(100.0 * AVG(readmit_30), 1)     AS readmit_pct
FROM diabetes_clean
GROUP BY 1
ORDER BY 1;
