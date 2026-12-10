# Diabetes Readmission Pipeline: S3 → Python → S3 → Athena

An end-to-end analytics pipeline on the UCI **Diabetes 130-US Hospitals (1999–2008)** dataset
(101,766 inpatient encounters). Raw CSVs land in S3, a Pandas job cleans them and writes Parquet
back to S3, and Athena queries the Parquet with standard SQL to find what drives 30-day readmission.

```mermaid
flowchart LR
    A[UCI CSVs<br/>diabetic_data.csv<br/>IDS_mapping.csv] -->|boto3<br/>upload_raw.py| B[(S3 raw/)]
    B -->|Pandas<br/>clean.py| C[(S3 clean/<br/>Parquet)]
    C -->|External table<br/>00_create_table.sql| D[Athena SQL<br/>01–05_*.sql]
    D --> E[Results CSV<br/>+ Plotly chart]
```

## Repo layout

| Path | What it does |
|---|---|
| `src/upload_raw.py` | Uploads the two raw files to `s3://$S3_BUCKET/raw/` |
| `src/clean.py` | Cleans the data and writes `clean/diabetes_clean.parquet` (local or `--s3`) |
| `sql/00_create_table.sql` | Athena database and external table over `clean/` |
| `sql/01–05_*.sql` | Readmission by age, length of stay, A1C, prior inpatient visits and specialty |
| `src/run_queries_duckdb.py` | Runs the same SQL with DuckDB, locally or over S3, and saves `results/*.csv` |
| `src/make_chart.py` | Builds the Plotly chart in `charts/` |

## Data problems fixed

| Problem | Fix | Why |
|---|---|---|
| Missing values are written as `?` | `na_values="?"` | So pandas sees them as nulls, not as a category |
| `"None"` in `A1Cresult` and `max_glu_serum` means *test not performed* | `keep_default_na=False` | Otherwise pandas turns `"None"` into NaN and wipes out 83% of the A1C column's real meaning |
| `weight` is 96.9% missing | Dropped the column | Too sparse to impute honestly |
| Admission type, discharge disposition and admission source are bare integer codes | Parsed `IDS_mapping.csv`, which is **three lookup tables stacked in one CSV**, split on the blank separator rows, and left-joined a `*_desc` column for each | Readable results, and no join needed at query time |
| 2,423 encounters ended in death or hospice (discharge IDs 11, 13, 14, 19, 20, 21) | Removed | These patients cannot be readmitted, so keeping them biases the rate down |
| The target is three-valued (`<30`, `>30`, `NO`) | Added `readmit_30` = 1 if `<30`, else 0 | A binary flag makes `AVG(readmit_30)` the rate directly |
| Column names like `glyburide-metformin` | Hyphens → underscores, lowercase | Hyphens are invalid unquoted identifiers in Athena/Hive; Athena lowercases names |
| `medical_specialty` is 49% missing | Kept, labelled `'Unknown'` in SQL with `COALESCE` | Dropping half the rows would bias every other query |

**Result:** 101,766 → **99,343 rows**, 53 columns; 19.2 MB CSV → **2.8 MB Snappy Parquet** (about 85% smaller).
Overall 30-day readmission rate: **11.4%**.

## Findings

![Readmission by prior inpatient visits](charts/readmission_by_prior_inpatient.png)

1. **Prior inpatient visits are the strongest signal.** Patients with no inpatient visits in the
   prior year were readmitted 8.6% of the time. Patients with 4 or more were readmitted 31.4% of the time,
   which is 3.7× higher and 2.75× the overall rate (`04_readmission_by_prior_inpatient.sql`).
2. **Longer stays carry more risk.** Readmission rises from 9.3% for 1–2 day stays to 14.5% for
   8–10 day stays (`02_readmission_by_length_of_stay.sql`).
3. **Most patients were never tested for A1C.** 83% of encounters had no HbA1c test, and those
   patients were readmitted at 11.7%, against 9.8–10.1% for tested patients
   (`03_readmission_by_a1c.sql`). By specialty, Nephrology admissions had the highest rate at 16.1%
   (`05_readmission_by_specialty.sql`).

These are descriptive associations, not causal effects. For example, sicker patients both stay longer and come back sooner.

## How to run

```bash
pip install -r requirements.txt
aws configure                      # keys live in ~/.aws/credentials, never in this repo
export S3_BUCKET=your-unique-bucket-name
export AWS_REGION=ap-south-1
```

1. Put `diabetic_data.csv` and `IDS_mapping.csv` in `data/raw/` (git-ignored).
2. `python src/upload_raw.py`
3. `python src/clean.py --s3`
4. Athena: **Settings → Manage → Query result location** = `s3://$S3_BUCKET/athena-results/`,
   then run `sql/00_create_table.sql` (replace `YOUR_BUCKET`), then `sql/01`–`05`.
   *No Athena?* Run `python src/run_queries_duckdb.py --s3`. It runs the same SQL with DuckDB over the same S3 Parquet.
5. `python src/make_chart.py`

Everything also runs offline: `python src/clean.py && python src/run_queries_duckdb.py`.

## Cleanup

Delete the Athena table and database (`DROP TABLE diabetes.diabetes_clean; DROP DATABASE diabetes;`),
empty and delete the bucket (`aws s3 rb s3://$S3_BUCKET --force`), and deactivate the IAM access key.

Data: Strack et al. (2014), UCI Machine Learning Repository, CC BY 4.0.

## Screenshots

All queries run in Athena over the S3 Parquet. Each analysis query scanned only 37-69 KB of the 2.8 MB file:

![Athena queries](docs/screenshots/athena_queries.png)


---

**Author:** Aditya Tomar | [GitHub @ygdarsill](https://github.com/ygdarsill)

