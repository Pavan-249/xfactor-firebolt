-- Assumes a Firebolt table or view already points to the good XTable metadata.
SELECT count(*)
FROM xfactor.nyc_taxi_hudi
WHERE pickup_month = '2023-03';
