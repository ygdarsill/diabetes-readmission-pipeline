"""Shared settings. The bucket name comes from an environment variable so it never sits in git.
AWS credentials come from `aws configure` (~/.aws/credentials), never from this repo."""
import os

BUCKET = os.environ.get("S3_BUCKET")          # e.g. export S3_BUCKET=aditya-diabetes-pipeline
REGION = os.environ.get("AWS_REGION", "ap-south-1")
RAW_PREFIX = "raw/"
CLEAN_PREFIX = "clean/"
RAW_FILES = ["diabetic_data.csv", "IDS_mapping.csv"]
LOCAL_RAW = "data/raw"
LOCAL_CLEAN = "data/clean"
