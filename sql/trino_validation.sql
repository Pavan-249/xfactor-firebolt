CALL iceberg.system.register_table(
  schema_name => 'xfactor',
  table_name => 'xtable_good',
  table_location => 's3://xfactor-firebolt-bucket/xfactor/xtable/nyc_taxi_hudi',
  metadata_file_name => 'v3.metadata.json'
);

CALL iceberg.system.register_table(
  schema_name => 'xfactor',
  table_name => 'xtable_bad',
  table_location => 's3://xfactor-firebolt-bucket/xfactor/bad_layout/nyc_taxi_hudi_bad',
  metadata_file_name => 'v3.metadata.json'
);

SELECT count(*)
FROM iceberg.xfactor.xtable_good
WHERE pickup_month = '2023-03';

SELECT count(*)
FROM iceberg.xfactor.xtable_bad
WHERE pickup_month = '2023-03';

SELECT regexp_extract(file_path, 'pickup_month=([^/]+)', 1) AS pickup_month, record_count
FROM iceberg.xfactor."xtable_good$files"
ORDER BY pickup_month;

SELECT regexp_extract(file_path, 'layout_bucket=([^/]+)', 1) AS layout_bucket, record_count
FROM iceberg.xfactor."xtable_bad$files"
ORDER BY record_count;

SELECT sum(record_count)
FROM iceberg.xfactor."xtable_bad$files";
