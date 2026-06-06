from pathlib import Path
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    concat_ws,
    monotonically_increasing_id,
    date_format,
)

BASE_DIR = Path.cwd()
NORMALIZED_DIR = BASE_DIR / "data" / "normalized"
HUDI_PATH = BASE_DIR / "warehouse" / "hudi" / "nyc_taxi_hudi"

if not NORMALIZED_DIR.exists():
    sys.exit(f"Missing {NORMALIZED_DIR}. Run scripts/02_normalize_taxi_data.py first.")

spark = (
    SparkSession.builder
    .appName("XFactorWriteHudi")
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
    .config(
        "spark.jars.packages",
        "org.apache.hudi:hudi-spark3.4-bundle_2.12:0.14.1"
    )
    .config("spark.sql.extensions", "org.apache.spark.sql.hudi.HoodieSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.hudi.catalog.HoodieCatalog")
    .config("spark.sql.parquet.inferTimestampNTZ.enabled", "false")
    .config("spark.sql.session.timeZone", "UTC")
    .config("spark.sql.shuffle.partitions", "8")
    .getOrCreate()
)

print(f"Reading normalized Parquet from {NORMALIZED_DIR}")
df = spark.read.parquet(str(NORMALIZED_DIR))
df = (
    df.withColumn("tpep_pickup_datetime", col("tpep_pickup_datetime").cast("timestamp"))
    .withColumn("tpep_dropoff_datetime", col("tpep_dropoff_datetime").cast("timestamp"))
)

df = df.filter(
    (col("tpep_pickup_datetime") >= "2023-01-01 00:00:00") &
    (col("tpep_pickup_datetime") < "2024-01-01 00:00:00")
)

df = df.withColumn("pickup_month", date_format(col("tpep_pickup_datetime"), "yyyy-MM"))

df = df.withColumn(
    "ride_id",
    concat_ws(
        "_",
        col("VendorID").cast("string"),
        col("tpep_pickup_datetime").cast("string"),
        col("PULocationID").cast("string"),
        col("DOLocationID").cast("string"),
        monotonically_increasing_id().cast("string"),
    )
)

df = df.repartition("pickup_month").sortWithinPartitions("tpep_pickup_datetime")

print("Rows to write:", df.count())

hudi_options = {
    "hoodie.table.name": "nyc_taxi_hudi",
    "hoodie.datasource.write.table.type": "COPY_ON_WRITE",
    "hoodie.datasource.write.operation": "bulk_insert",

    "hoodie.datasource.write.recordkey.field": "ride_id",
    "hoodie.datasource.write.precombine.field": "tpep_pickup_datetime",
    "hoodie.datasource.write.partitionpath.field": "pickup_month",
    "hoodie.datasource.write.hive_style_partitioning": "true",

    "hoodie.bulkinsert.sort.mode": "PARTITION_SORT",
    "hoodie.parquet.small.file.limit": "0",
    "hoodie.parquet.max.file.size": str(128 * 1024 * 1024),

    "hoodie.metadata.enable": "false",
}

print(f"Writing Hudi table to {HUDI_PATH}")

(
    df.write
    .format("hudi")
    .options(**hudi_options)
    .mode("overwrite")
    .save(str(HUDI_PATH))
)

print("Hudi write complete")
spark.stop()
