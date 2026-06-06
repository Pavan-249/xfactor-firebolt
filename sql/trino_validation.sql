SELECT count(*)
FROM iceberg.xfactor.nyc_taxi_hudi
WHERE pickup_month = '2023-03';

SELECT count(*)
FROM iceberg.xfactor.nyc_taxi_hudi_bad
WHERE pickup_month = '2023-03';
