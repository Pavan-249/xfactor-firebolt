from pathlib import Path
import pyarrow.parquet as pq

ICEBERG_DIR = Path("warehouse/iceberg_native/xfactor/nyc_taxi_iceberg")

files = sorted(ICEBERG_DIR.glob("data/pickup_month=*/*.parquet"))

print("Native Iceberg parquet files:", len(files))

for path in files[:30]:
    pf = pq.ParquetFile(path)

    pickup_idx = pf.schema_arrow.get_field_index("tpep_pickup_datetime")
    total_rows = pf.metadata.num_rows

    mins = []
    maxs = []

    for rg in range(pf.metadata.num_row_groups):
        col = pf.metadata.row_group(rg).column(pickup_idx)
        stats = col.statistics
        if stats is not None:
            mins.append(stats.min)
            maxs.append(stats.max)

    print("=" * 80)
    print(path)
    print("Rows:", total_rows)
    print("Row groups:", pf.metadata.num_row_groups)
    print("Pickup min:", min(mins) if mins else None)
    print("Pickup max:", max(maxs) if maxs else None)
