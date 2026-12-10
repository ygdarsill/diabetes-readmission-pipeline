"""Run every sql/0[1-9]*.sql against the clean Parquet with DuckDB and save results to results/.
Same SQL works in Athena. Use this if Athena is unavailable on your account, or to test locally.

  python src/run_queries_duckdb.py                       # local Parquet
  python src/run_queries_duckdb.py --s3                  # s3://$S3_BUCKET/clean/ (needs AWS creds)
"""
import argparse
import glob
import os

import duckdb

from config import BUCKET, REGION, CLEAN_PREFIX, LOCAL_CLEAN


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s3", action="store_true")
    args = ap.parse_args()
    con = duckdb.connect()
    if args.s3:
        con.execute("INSTALL httpfs; LOAD httpfs;")
        con.execute(f"CREATE SECRET (TYPE s3, PROVIDER credential_chain, REGION '{REGION}');")
        src = f"s3://{BUCKET}/{CLEAN_PREFIX}*.parquet"
    else:
        src = os.path.join(LOCAL_CLEAN, "*.parquet")
    con.execute(f"CREATE VIEW diabetes_clean AS SELECT * FROM read_parquet('{src}')")

    os.makedirs("results", exist_ok=True)
    for path in sorted(glob.glob("sql/0[1-9]_*.sql")):
        df = con.execute(open(path).read()).df()
        name = os.path.splitext(os.path.basename(path))[0]
        df.to_csv(f"results/{name}.csv", index=False)
        print(f"\n== {name} ==\n{df.to_string(index=False)}")


if __name__ == "__main__":
    main()
