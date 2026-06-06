import os
from pathlib import Path
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, date_format

BASE_DIR = Path.cwd()
NORMALIZED_DIR = BASE_DIR / "data" / "normalized"

S3_BUCKET = os.getenv("XFACTOR_S3_BUCKET", "xfactor-firebolt-bucket")
NATIVE_PREFIX = os.getenv("XFACTOR_NATIVE_PREFIX", "xfactor/native")
AWS_REGION = os.getenv("AWS_REGION", "us-west-2")
WAREHOUSE_DIR = f"s3a://{S3_BUCKET}/{NATIVE_PREFIX}"

if not NORMALIZED_DIR.exists():
    sys.exit(f"Missing {NORMALIZED_DIR}. Run scripts/02_normalize_taxi_data.py first.")

spark = (
    SparkSession.builder
    .appName("XFactorWriteNativeIcebergS3")
    .config("spark.sql.session.timeZone", "UTC")
    .config("spark.sql.shuffle.partitions", "8")
    .config(
        "spark.jars.packages",
        ",".join([
            "org.apache.iceberg:iceberg-spark-runtime-3.4_2.12:1.9.2",
            "org.apache.hadoop:hadoop-aws:3.3.4",
            "com.amazonaws:aws-java-sdk-bundle:1.12.262",
        ])
    )
    .config("spark.sql.catalog.local", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.local.type", "hadoop")
    .config("spark.sql.catalog.local.warehouse", WAREHOUSE_DIR)
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.hadoop.fs.s3a.aws.credentials.provider", "com.amazonaws.auth.DefaultAWSCredentialsProviderChain")
    .config("spark.hadoop.fs.s3a.endpoint.region", AWS_REGION)
    .getOrCreate()
)

print(f"Reading normalized Parquet from {NORMALIZED_DIR}")

df = spark.read.parquet(str(NORMALIZED_DIR))

df = (
    df
    .withColumn("tpep_pickup_datetime", col("tpep_pickup_datetime").cast("timestamp"))
    .withColumn("tpep_dropoff_datetime", col("tpep_dropoff_datetime").cast("timestamp"))
)

df = df.filter(
    (col("tpep_pickup_datetime") >= "2023-01-01 00:00:00") &
    (col("tpep_pickup_datetime") < "2024-01-01 00:00:00")
)

df = df.withColumn("pickup_month", date_format(col("tpep_pickup_datetime"), "yyyy-MM"))
df = df.repartition("pickup_month").sortWithinPartitions("tpep_pickup_datetime")

print("Rows to write:", df.count())

spark.sql("CREATE NAMESPACE IF NOT EXISTS local.xfactor")
spark.sql("DROP TABLE IF EXISTS local.xfactor.nyc_taxi_iceberg")

df.writeTo("local.xfactor.nyc_taxi_iceberg") \
    .using("iceberg") \
    .partitionedBy("pickup_month") \
    .tableProperty("format-version", "2") \
    .create()

print("S3 native Iceberg write complete")
spark.stop()
