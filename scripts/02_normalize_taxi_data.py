from pathlib import Path
import sys
import pyarrow as pa
import pyarrow.parquet as pq
import pyarrow.compute as pc
from datetime import datetime

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/normalized")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_COLUMNS = [
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "RatecodeID",
    "store_and_fwd_flag",
    "PULocationID",
    "DOLocationID",
    "payment_type",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "airport_fee",
    "pickup_date",
    "pickup_month",
]

def normalize_table(path: Path) -> pa.Table:
    table = pq.read_table(path)

    # Normalize column name difference: Airport_fee -> airport_fee
    if "Airport_fee" in table.column_names and "airport_fee" not in table.column_names:
        table = table.rename_columns([
            "airport_fee" if name == "Airport_fee" else name
            for name in table.column_names
        ])

    cols = {}

    cols["VendorID"] = pc.cast(table["VendorID"], pa.int64())
    cols["tpep_pickup_datetime"] = pc.cast(table["tpep_pickup_datetime"], pa.timestamp("us"))
    cols["tpep_dropoff_datetime"] = pc.cast(table["tpep_dropoff_datetime"], pa.timestamp("us"))

    # Keep nullable numeric IDs as double because Jan has doubles.
    # This avoids unsafe cast issues if nulls/NaNs appear.
    cols["passenger_count"] = pc.cast(table["passenger_count"], pa.float64())
    cols["trip_distance"] = pc.cast(table["trip_distance"], pa.float64())
    cols["RatecodeID"] = pc.cast(table["RatecodeID"], pa.float64())

    cols["store_and_fwd_flag"] = pc.cast(table["store_and_fwd_flag"], pa.string())

    cols["PULocationID"] = pc.cast(table["PULocationID"], pa.int64())
    cols["DOLocationID"] = pc.cast(table["DOLocationID"], pa.int64())
    cols["payment_type"] = pc.cast(table["payment_type"], pa.int64())

    money_cols = [
        "fare_amount",
        "extra",
        "mta_tax",
        "tip_amount",
        "tolls_amount",
        "improvement_surcharge",
        "total_amount",
        "congestion_surcharge",
        "airport_fee",
    ]

    for col in money_cols:
        cols[col] = pc.cast(table[col], pa.float64())

    pickup_ts = cols["tpep_pickup_datetime"]
    cols["pickup_date"] = pc.cast(pickup_ts, pa.date32())

    # yyyy-MM string for partitioning/debugging
    year = pc.year(pickup_ts)
    month = pc.month(pickup_ts)

    month_str = pc.binary_join_element_wise(
        pc.cast(year, pa.string()),
        pc.utf8_lpad(pc.cast(month, pa.string()), 2, "0"),
        "-"
    )
    cols["pickup_month"] = month_str

    normalized = pa.table(cols)

    start_2023 = pa.scalar(datetime(2023, 1, 1, 0, 0, 0), pa.timestamp("us"))
    end_2024 = pa.scalar(datetime(2024, 1, 1, 0, 0, 0), pa.timestamp("us"))

    valid_2023 = pc.and_(
        pc.greater_equal(normalized["tpep_pickup_datetime"], start_2023),
        pc.less(normalized["tpep_pickup_datetime"], end_2024)
    )

    normalized = normalized.filter(valid_2023)

    return normalized.select(TARGET_COLUMNS)


def main():
    files = sorted(RAW_DIR.glob("yellow_tripdata_*.parquet"))
    if not files:
        sys.exit(f"No raw files found in {RAW_DIR}. Run scripts/01_download_or_prepare_data.py first.")

    for path in files:
        print(f"Normalizing {path}")
        table = normalize_table(path)

        output_path = OUT_DIR / path.name
        pq.write_table(
            table,
            output_path,
            compression="zstd",
            row_group_size=250_000,
        )

        print(f"Wrote {output_path}")
        print(f"Rows: {table.num_rows}")


if __name__ == "__main__":
    main()
