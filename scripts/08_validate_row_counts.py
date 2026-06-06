from pathlib import Path
import sys
import pyarrow.parquet as pq
import pyarrow.compute as pc

NORMALIZED_DIR = Path("data/normalized")
FILES = sorted(NORMALIZED_DIR.glob("yellow_tripdata_*.parquet"))

if not FILES:
    sys.exit(f"No normalised files found in {NORMALIZED_DIR}. Run scripts/02_normalize_taxi_data.py first.")

total_rows = 0

for path in FILES:
    table = pq.read_table(path, columns=[
        "tpep_pickup_datetime",
        "pickup_date",
        "pickup_month",
        "total_amount",
        "trip_distance"
    ])

    rows = table.num_rows
    total_rows += rows

    pickup_min = pc.min(table["tpep_pickup_datetime"]).as_py()
    pickup_max = pc.max(table["tpep_pickup_datetime"]).as_py()

    months = table["pickup_month"].unique().to_pylist()

    print("=" * 80)
    print(path)
    print("Rows:", rows)
    print("Pickup min:", pickup_min)
    print("Pickup max:", pickup_max)
    print("Pickup months:", sorted(months)[:10])

print("=" * 80)
print("Total rows:", total_rows)
