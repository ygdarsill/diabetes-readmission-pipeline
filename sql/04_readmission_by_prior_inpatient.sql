-- 30-day readmission by inpatient visits in the year before the encounter.
-- CTE buckets the visits; the window function gives the overall rate for a lift ratio.
WITH bucketed AS (
    SELECT CASE WHEN number_inpatient >= 4 THEN '4+'
                ELSE CAST(number_inpatient AS VARCHAR) END AS prior_inpatient,
           readmit_30
    FROM diabetes_clean
),
rates AS (
    SELECT prior_inpatient,
           COUNT(*)          AS encounters,
           CAST(SUM(readmit_30) AS BIGINT) AS readmits_30
    FROM bucketed
    GROUP BY prior_inpatient
)
SELECT prior_inpatient,
       encounters,
       ROUND(100.0 * readmits_30 / encounters, 1)                       AS readmit_pct,
       ROUND((1.0 * readmits_30 / encounters)
             / (1.0 * SUM(readmits_30) OVER () / SUM(encounters) OVER ()), 2) AS lift_vs_overall
FROM rates
ORDER BY prior_inpatient;
