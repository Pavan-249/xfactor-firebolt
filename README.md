# XFactor Firebolt

This repo checks whether Apache XTable preserves pruning-relevant Iceberg metadata when a Hudi COPY_ON_WRITE table is translated to Iceberg metadata.

The finding is simple: XTable preserved pruning opportunities in this test, but it could not fix a bad physical layout. This is not a benchmark.

## Architecture

NYC Yellow Taxi data for January to March 2023 is downloaded, normalised, and written into three tables:

| Table | Storage | Layout |
|---|---|---|
| Native Iceberg | Iceberg | Partitioned by `pickup_month` |
| Hudi good layout | Hudi COW, read through XTable Iceberg metadata | Partitioned by `pickup_month` |
| Hudi bad layout | Hudi COW, read through XTable Iceberg metadata | All rows in `layout_bucket=all` |

Firebolt is used for structured query profile inspection. Trino is used as a second-reader validation. The result is about layout-dependent pruning, not a general performance comparison between engines.

## Requirements

- Python 3.11
- PySpark 3.4.2
- Apache Hudi Spark bundle 0.14.1
- Apache Iceberg Spark runtime 1.9.2
- Apache XTable utilities bundled jar
- Docker, for Trino validation
- AWS credentials with access to the S3 paths used in the experiment

## Environment Variables

Copy `.env.example` to `.env` and fill the real values locally. Do not commit `.env`.

Required for S3 and Trino:

- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_REGION`
- `TRINO_ICEBERG_WAREHOUSE`

Optional path settings:

- `XFACTOR_S3_BUCKET`
- `XFACTOR_NATIVE_PREFIX`
- `XFACTOR_HUDI_GOOD_PREFIX`
- `XFACTOR_HUDI_BAD_PREFIX`

## Experiment Pipeline

```bash
python scripts/01_download_or_prepare_data.py
python scripts/02_normalize_taxi_data.py
python scripts/03_write_native_iceberg.py
python scripts/04_write_hudi_good_layout.py
python scripts/05_write_hudi_bad_layout.py
bash scripts/06_run_xtable_sync.sh configs/xtable_good_layout.yaml
bash scripts/06_run_xtable_sync.sh configs/xtable_bad_layout.yaml
python scripts/08_validate_row_counts.py
```

These scripts document the experiment pipeline. Re-running it needs AWS credentials, the XTable bundled jar, Spark/Hudi dependencies, and S3 write access. The SQL files and evidence notes document the completed validation.

The local development variants are kept with `_local` suffixes and write under `warehouse/`.

## Firebolt Validation

Use `sql/firebolt_read_iceberg_validation.sql` for the direct `READ_ICEBERG` validation. The other Firebolt SQL files assume views or external tables already exist. Use Firebolt query profiles to inspect file listing, selected files, rows scanned, and final rows.

Metadata paths used:

- Native Iceberg: `s3://xfactor-firebolt-bucket/xfactor/native/xfactor/nyc_taxi_iceberg/metadata/v1.metadata.json`
- Good XTable: `s3://xfactor-firebolt-bucket/xfactor/xtable/nyc_taxi_hudi/metadata/v3.metadata.json`
- Bad XTable: `s3://xfactor-firebolt-bucket/xfactor/bad_layout/nyc_taxi_hudi_bad/metadata/v3.metadata.json`

## Trino Validation

Start Trino from `configs/trino` after loading `.env`:

```bash
cd configs/trino
docker compose --env-file ../../.env up
```

Then run `sql/trino_validation.sql`. Trino is used only to validate that a second reader sees the same row counts and scan pattern.

### Trino JDBC catalog initialization

The working Trino setup used the Iceberg JDBC catalog backed by Postgres. Create the catalog tables before running `register_table`:

```sql
CREATE TABLE IF NOT EXISTS iceberg_tables (
  catalog_name VARCHAR(255) NOT NULL,
  table_namespace VARCHAR(255) NOT NULL,
  table_name VARCHAR(255) NOT NULL,
  metadata_location VARCHAR(1000),
  previous_metadata_location VARCHAR(1000),
  iceberg_type VARCHAR(5),
  PRIMARY KEY (catalog_name, table_namespace, table_name)
);

CREATE TABLE IF NOT EXISTS iceberg_namespace_properties (
  catalog_name VARCHAR(255) NOT NULL,
  namespace VARCHAR(255) NOT NULL,
  property_key VARCHAR(255),
  property_value VARCHAR(1000),
  PRIMARY KEY (catalog_name, namespace, property_key)
);
```

Nessie was not used for the final validation because Trino reported that `registerTable` is not supported for Iceberg Nessie catalogs.

## Results

| Engine | Table | Layout | Final rows | Rows scanned |
|---|---|---|---:|---:|
| Firebolt | Native Iceberg | Good month layout | 3,403,619 | 3,403,619 |
| Firebolt | XTable Iceberg | Good month layout | 3,403,619 | 3,403,619 |
| Firebolt | XTable Iceberg | Bad mixed layout | 3,403,619 | 9,384,433 |
| Trino | XTable Iceberg | Good month layout | 3,403,619 | 3.4M |
| Trino | XTable Iceberg | Bad mixed layout | 3,403,619 | 9.38M |

## Limitations

- This covers Hudi COPY_ON_WRITE only.
- This does not cover Hudi MOR.
- This does not prove that XTable preserves all stats in all cases.
- This does not compare Firebolt and Trino performance.
- The bad-layout case scans all rows because the files contain mixed months, even though the query predicate is selective.

## Blog Positioning Note

Frame this as a reproducibility note on Iceberg metadata pruning. The useful takeaway is that metadata translation can preserve pruning when the source layout is good, but physical layout still decides how much work the reader must do.
