-- Assumes a Firebolt table or view already points to the native Iceberg metadata.
SELECT count(*)
FROM xfactor.nyc_taxi_iceberg
WHERE pickup_month = '2023-03';
