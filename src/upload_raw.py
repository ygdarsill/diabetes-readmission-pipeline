"""Step 3: upload the two raw UCI files to s3://$S3_BUCKET/raw/ ."""
import os
import boto3
from config import BUCKET, REGION, RAW_PREFIX, RAW_FILES, LOCAL_RAW


def main():
    if not BUCKET:
        raise SystemExit("Set S3_BUCKET first, e.g. export S3_BUCKET=my-bucket")
    s3 = boto3.client("s3", region_name=REGION)
    for name in RAW_FILES:
        path = os.path.join(LOCAL_RAW, name)
        key = RAW_PREFIX + name
        s3.upload_file(path, BUCKET, key)
        print(f"uploaded {path} -> s3://{BUCKET}/{key}")


if __name__ == "__main__":
    main()
