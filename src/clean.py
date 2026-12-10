"""Steps 4-5: clean diabetic_data.csv and write Parquet.

  python src/clean.py            # local: data/raw -> data/clean
  python src/clean.py --s3       # cloud: s3://$S3_BUCKET/raw/ -> s3://$S3_BUCKET/clean/
"""
import argparse
import io
import os

import pandas as pd

from config import BUCKET, REGION, RAW_PREFIX, CLEAN_PREFIX, LOCAL_RAW, LOCAL_CLEAN

# Discharge codes for patients who died or went to hospice: they cannot be readmitted,
# so keeping them would bias the readmission rate downward.
EXCLUDED_DISCHARGE_IDS = {11, 13, 14, 19, 20, 21}
ID_COLUMNS = ["admission_type_id", "discharge_disposition_id", "admission_source_id"]


def read_bytes(name, use_s3):
    if use_s3:
        import boto3
        s3 = boto3.client("s3", region_name=REGION)
        return s3.get_object(Bucket=BUCKET, Key=RAW_PREFIX + name)["Body"].read()
    with open(os.path.join(LOCAL_RAW, name), "rb") as f:
        return f.read()


def parse_mapping(raw: bytes) -> dict:
    """IDS_mapping.csv is three lookup tables stacked in one file, separated by a blank ',' line.
    Each block starts with its own header row: <id_column>,description."""
    text = raw.decode("utf-8")
    blocks = [b for b in text.replace("\r\n", "\n").split("\n,\n") if b.strip()]
    tables = {}
    for block in blocks:
        df = pd.read_csv(io.StringIO(block), dtype=str, keep_default_na=False)
        id_col = df.columns[0].strip()
        df.columns = [id_col, "description"]
        df[id_col] = df[id_col].str.strip().astype(int)
        df["description"] = df["description"].str.strip()
        tables[id_col] = df
    assert set(tables) == set(ID_COLUMNS), f"unexpected mapping blocks: {list(tables)}"
    return tables


def clean(data_raw: bytes, mapping_raw: bytes) -> tuple[pd.DataFrame, dict]:
    stats = {}
    # "?" is the dataset's missing marker. keep_default_na=False stops pandas from turning
    # the literal string "None" (test not performed, in A1Cresult / max_glu_serum) into NaN.
    df = pd.read_csv(io.BytesIO(data_raw), na_values="?", keep_default_na=False, low_memory=False)
    stats["rows_raw"] = len(df)
    stats["weight_missing_pct"] = round(100 * df["weight"].isna().mean(), 1)
    stats["a1c_none_pct"] = round(100 * (df["A1Cresult"] == "None").mean(), 1)

    # weight is ~97% missing: no imputation would be honest, so drop the column.
    df = df.drop(columns=["weight"])

    # Attach human-readable descriptions to the three ID code columns.
    for id_col, table in parse_mapping(mapping_raw).items():
        desc_col = id_col.replace("_id", "_desc")
        df = df.merge(table.rename(columns={"description": desc_col}), on=id_col, how="left")

    # Remove encounters that ended in death or hospice.
    before = len(df)
    df = df[~df["discharge_disposition_id"].isin(EXCLUDED_DISCHARGE_IDS)].copy()
    stats["rows_removed_expired_hospice"] = before - len(df)

    # Target: readmitted within 30 days.
    df["readmit_30"] = (df["readmitted"] == "<30").astype("int8")

    # Athena/Hive identifiers: no hyphens; lowercase so names match Parquet columns exactly.
    df.columns = [c.replace("-", "_").lower() for c in df.columns]

    stats["rows_clean"] = len(df)
    stats["columns_clean"] = df.shape[1]
    stats["readmit_30_pct"] = round(100 * df["readmit_30"].mean(), 2)
    return df, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s3", action="store_true", help="read raw/ from S3 and write clean/ to S3")
    args = ap.parse_args()
    if args.s3 and not BUCKET:
        raise SystemExit("Set S3_BUCKET first")

    df, stats = clean(read_bytes("diabetic_data.csv", args.s3), read_bytes("IDS_mapping.csv", args.s3))

    buf = io.BytesIO()
    df.to_parquet(buf, index=False, engine="pyarrow", compression="snappy")
    if args.s3:
        import boto3
        key = CLEAN_PREFIX + "diabetes_clean.parquet"
        boto3.client("s3", region_name=REGION).put_object(Bucket=BUCKET, Key=key, Body=buf.getvalue())
        print(f"wrote s3://{BUCKET}/{key}")
    else:
        os.makedirs(LOCAL_CLEAN, exist_ok=True)
        out = os.path.join(LOCAL_CLEAN, "diabetes_clean.parquet")
        with open(out, "wb") as f:
            f.write(buf.getvalue())
        print(f"wrote {out}")
    print(f"parquet size: {len(buf.getvalue())/1e6:.2f} MB")
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
