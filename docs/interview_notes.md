# Interview prep: why each choice

**Why `na_values="?"`?** The dataset marks missing values with `?`. Without this, `race` would have a
"?" category and numeric columns could be read as strings.

**Why `keep_default_na=False`?** pandas treats the string "None" as NaN by default. In this data,
"None" in `A1Cresult` means *the test was not done*, which is a real clinical state. It covers 83% of rows and has
a higher readmission rate (11.7%) than any tested group. Converting it to NaN would erase that finding.

**Why drop `weight`?** It is 96.9% missing. Imputing from 3% of rows would invent data, and dropping
rows would leave about 3,000 encounters. Removing the column costs nothing.

**Why remove expired/hospice patients?** A patient who died cannot be readmitted, so they are always
`readmit_30 = 0` for structural reasons. Including them biases the rate down and confounds any comparison
with discharge type. That removed 2,423 rows.

**Why not drop the 49% missing `medical_specialty`?** Dropping rows would throw away half the data and
skew every other query. I kept them and labelled them 'Unknown' at query time.

**Why `<30` only for the target?** Readmission within 30 days is the standard quality metric (CMS HRRP penalises it).
`>30` is a different event.

**Why one row per encounter, not per patient?** The data has 99,343 encounters from 69,990 patients. For
descriptive rates per encounter that's fine. For a predictive model I'd keep only each patient's first
encounter so the same person doesn't appear in both train and test.

**Why Parquet?**
- *Columnar:* Athena reads only the columns a query touches, and it **bills per TB scanned** ($5/TB).
  A query on `age` and `readmit_30` reads 2 of 53 columns.
- *Compressed:* Snappy took 19.2 MB of CSV down to 2.8 MB, so there's less to store and scan.
- *Typed schema:* types are stored in the file, so there's no CSV re-parsing or quoting bugs, and the
  Athena DDL maps one-to-one.
- *Splittable with row-group stats:* engines can skip row groups using min/max statistics.

**Why Athena (serverless) rather than RDS?** No server to run or pay for while idle, it queries the files in
place, and you pay per query. That fits a batch, read-heavy analytics workload.

**Why lowercase and underscores in column names?** Athena/Hive identifiers can't contain hyphens unquoted,
and Athena lowercases column names, so matching the Parquet names exactly avoids null-column mismatches.

**Window function and CTE?** Query 04 uses CTEs to bucket and aggregate, then `SUM(...) OVER ()` to compute
the overall rate in the same pass for a lift ratio. Query 05 uses `RANK() OVER (ORDER BY readmit_rate DESC)`.
Query 03 uses `SUM(COUNT(*)) OVER ()` for share-of-total.
