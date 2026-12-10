-- 30-day readmission by admitting physician specialty (specialties with >= 500 encounters).
-- medical_specialty is ~49% missing, so missing values are labelled 'Unknown' and kept.
WITH by_specialty AS (
    SELECT COALESCE(medical_specialty, 'Unknown') AS specialty,
           COUNT(*)                               AS encounters,
           AVG(readmit_30)                        AS readmit_rate
    FROM diabetes_clean
    GROUP BY COALESCE(medical_specialty, 'Unknown')
    HAVING COUNT(*) >= 500
)
SELECT RANK() OVER (ORDER BY readmit_rate DESC)  AS risk_rank,
       specialty,
       encounters,
       ROUND(100.0 * readmit_rate, 1)            AS readmit_pct
FROM by_specialty
ORDER BY risk_rank;
