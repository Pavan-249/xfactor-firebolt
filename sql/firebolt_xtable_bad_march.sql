-- Assumes a Firebolt table or view already points to the bad XTable metadata.
SELECT count(*)
FROM xfactor.nyc_taxi_hudi_bad
WHERE pickup_month = '2023-03';
