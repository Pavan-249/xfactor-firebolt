SELECT count(*)
FROM READ_ICEBERG(
  URL => 's3://xfactor-firebolt-bucket/xfactor/native/xfactor/nyc_taxi_iceberg/metadata/v1.metadata.json',
  AWS_ACCESS_KEY_ID => '<AWS_ACCESS_KEY_ID>',
  AWS_SECRET_ACCESS_KEY => '<AWS_SECRET_ACCESS_KEY>'
)
WHERE pickup_month = '2023-03';

SELECT count(*)
FROM READ_ICEBERG(
  URL => 's3://xfactor-firebolt-bucket/xfactor/xtable/nyc_taxi_hudi/metadata/v3.metadata.json',
  AWS_ACCESS_KEY_ID => '<AWS_ACCESS_KEY_ID>',
  AWS_SECRET_ACCESS_KEY => '<AWS_SECRET_ACCESS_KEY>'
)
WHERE pickup_month = '2023-03';

SELECT count(*)
FROM READ_ICEBERG(
  URL => 's3://xfactor-firebolt-bucket/xfactor/bad_layout/nyc_taxi_hudi_bad/metadata/v3.metadata.json',
  AWS_ACCESS_KEY_ID => '<AWS_ACCESS_KEY_ID>',
  AWS_SECRET_ACCESS_KEY => '<AWS_SECRET_ACCESS_KEY>'
)
WHERE pickup_month = '2023-03';

SELECT count(*)
FROM READ_ICEBERG(
  URL => 's3://xfactor-firebolt-bucket/xfactor/native/xfactor/nyc_taxi_iceberg/metadata/v1.metadata.json',
  AWS_ACCESS_KEY_ID => '<AWS_ACCESS_KEY_ID>',
  AWS_SECRET_ACCESS_KEY => '<AWS_SECRET_ACCESS_KEY>'
);

SELECT count(*)
FROM READ_ICEBERG(
  URL => 's3://xfactor-firebolt-bucket/xfactor/xtable/nyc_taxi_hudi/metadata/v3.metadata.json',
  AWS_ACCESS_KEY_ID => '<AWS_ACCESS_KEY_ID>',
  AWS_SECRET_ACCESS_KEY => '<AWS_SECRET_ACCESS_KEY>'
);

SELECT count(*)
FROM READ_ICEBERG(
  URL => 's3://xfactor-firebolt-bucket/xfactor/bad_layout/nyc_taxi_hudi_bad/metadata/v3.metadata.json',
  AWS_ACCESS_KEY_ID => '<AWS_ACCESS_KEY_ID>',
  AWS_SECRET_ACCESS_KEY => '<AWS_SECRET_ACCESS_KEY>'
);
