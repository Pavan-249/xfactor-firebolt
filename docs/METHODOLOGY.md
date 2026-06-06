# Methodology

## Data

- Dataset: NYC Yellow Taxi, January to March 2023
- Cleaned rows: 9,384,433
- March rows: 3,403,619
- Normalisation keeps trips with pickup timestamps in 2023 and writes Zstandard-compressed Parquet files.

## Tables

1. Native Iceberg table partitioned by `pickup_month`.
2. Hudi COPY_ON_WRITE table partitioned by `pickup_month`, translated to Iceberg metadata with XTable.
3. Hudi COPY_ON_WRITE table partitioned by `layout_bucket=all`, translated to Iceberg metadata with XTable.

The bad-layout table intentionally mixes months within each file. It is there to test whether metadata translation can overcome weak physical layout. It cannot.

## Validation

Firebolt is used because query profile JSON exposes file listing, metadata pruning, scan cardinality, and row filtering in a structured way. Trino is used as a second-reader sanity check.

This is not a benchmark. It does not claim Firebolt is faster than Trino, and it does not compare engine performance.

The scripts document the experiment pipeline. The evidence files and SQL document the completed validation. Re-running the full pipeline needs AWS credentials, the XTable bundled jar, Spark/Hudi dependencies, and S3 write access.

## Trino JDBC Catalog

The final Trino validation used the Iceberg JDBC catalog backed by Postgres. The catalog tables had to be created before `register_table` worked:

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

## Reproducibility Checklist

| Item | Value |
|---|---|
| Python | 3.11.15 |
| Spark / PySpark | 3.4.2 |
| Hudi | 0.14.1 |
| Iceberg | 1.9.2 |
| XTable | `xtable-utilities_2.12-0.2.0-SNAPSHOT-bundled.jar`; local source commit `754fd270` |
| Trino | 481 |
| Firebolt profiles | `evidence/firebolt_profiles/` |
| Native metadata | `s3://xfactor-firebolt-bucket/xfactor/native/xfactor/nyc_taxi_iceberg/metadata/v1.metadata.json` |
| Good XTable metadata | `s3://xfactor-firebolt-bucket/xfactor/xtable/nyc_taxi_hudi/metadata/v3.metadata.json` |
| Bad XTable metadata | `s3://xfactor-firebolt-bucket/xfactor/bad_layout/nyc_taxi_hudi_bad/metadata/v3.metadata.json` |
| Total cleaned rows | 9,384,433 |
| March rows | 3,403,619 |

## Scope

The scope is Hudi COPY_ON_WRITE only. Hudi MOR is future work.
