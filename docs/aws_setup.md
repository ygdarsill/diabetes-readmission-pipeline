# AWS setup and teardown checklist

## Setup (about 20 min)
1. Create an account at aws.amazon.com and pick the **Free plan**.
2. **Billing → Budgets → Create budget → Zero spend budget** (or a $1 monthly budget) with your email.
3. **IAM → Users → Create user** `pipeline-user`. Attach `AmazonS3FullAccess` and `AmazonAthenaFullAccess`.
   Then go to **Security credentials → Create access key → CLI**. Never use root keys.
4. Run `aws configure`, paste the key and secret, and set the region to `ap-south-1` (Mumbai) or the region your bucket is in.
5. **S3 → Create bucket** with a globally unique name in the same region. Keep "Block all public access" ON.
6. **Athena → Query editor → Settings → Manage** → result location `s3://<bucket>/athena-results/`.

## Screenshots to take before teardown
- S3 bucket showing `raw/`, `clean/` and `athena-results/`
- Athena editor with the `CREATE EXTERNAL TABLE` succeeding
- Athena running query 04 or 05 with the results grid and "Data scanned" visible
- Billing dashboard showing $0.00 or credits only

Save them in `docs/screenshots/` and link them from the README.

## Teardown
```sql
DROP TABLE IF EXISTS diabetes.diabetes_clean;
DROP DATABASE IF EXISTS diabetes;
```
```bash
aws s3 rb s3://$S3_BUCKET --force
```
Then go to **IAM → Users → pipeline-user → Security credentials** and deactivate and delete the access key.
