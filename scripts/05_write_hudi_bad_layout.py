import os
from pathlib import Path
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import lit, monotonically_increasing_id

BUCKET = os.getenv("XFACTOR_S3_BUCKET", "xfactor-firebolt-bucket")
BAD_LAYOUT_PREFIX = os.getenv("XFACTOR_HUDI_BAD_PREFIX", "xfactor/bad_layout/nyc_taxi_hudi_bad")
AWS_REGION = os.getenv("AWS_REGION", "us-west-2")
BASE_PATH = f"s3a://{BUCKET}/{BAD_LAYOUT_PREFIX}"
NORMALIZED_DIR = Path("data/normalized")

if not NORMALIZED_DIR.exists():
    sys.exit(f"Missing {NORMALIZED_DIR}. Run scripts/02_normalize_taxi_data.py first.")

spark = (
    SparkSession.builder
    .appName("xfactor-write-hudi-bad-layout-s3")
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
    .config("spark.sql.session.timeZone", "UTC")
    .config("spark.sql.parquet.inferTimestampNTZ.enabled", "false")
    .config(
        "spark.jars.packages",
        "org.apache.hudi:hudi-spark3.4-bundle_2.12:0.14.1,"
        "org.apache.hadoop:hadoop-aws:3.3.4,"
        "com.amazonaws:aws-java-sdk-bundle:1.12.262",
    )
    .config(
        "spark.hadoop.fs.s3a.aws.credentials.provider",
        "com.amazonaws.auth.DefaultAWSCredentialsProviderChain",
    )
    .config("spark.hadoop.fs.s3a.endpoint.region", AWS_REGION)
    .getOrCreate()
)

df = spark.read.parquet(str(NORMALIZED_DIR / "*.parquet"))

if "ride_id" not in df.columns:
    df = df.withColumn("ride_id", monotonically_increasing_id())

bad_df = (
    df.withColumn("layout_bucket", lit("all"))
      .repartition(4)
)

print("Rows:", bad_df.count())

(
    bad_df.write.format("hudi")
    .option("hoodie.table.name", "nyc_taxi_hudi_bad")
    .option("hoodie.datasource.write.table.type", "COPY_ON_WRITE")
    .option("hoodie.datasource.write.operation", "bulk_insert")
    .option("hoodie.datasource.write.recordkey.field", "ride_id")
    .option("hoodie.datasource.write.precombine.field", "tpep_pickup_datetime")
    .option("hoodie.datasource.write.partitionpath.field", "layout_bucket")
    .option("hoodie.datasource.write.hive_style_partitioning", "true")
    .option("hoodie.metadata.enable", "false")
    .option("hoodie.bulkinsert.shuffle.parallelism", "4")
    .mode("overwrite")
    .save(BASE_PATH)
)

print(f"Wrote bad-layout Hudi table to {BASE_PATH}")
spark.stop()
