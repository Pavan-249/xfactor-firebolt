-- Assumes Firebolt tables or views already point to the relevant Iceberg metadata.
SELECT count(*)
FROM xfactor.nyc_taxi_iceberg;

SELECT count(*)
FROM xfactor.nyc_taxi_hudi;

SELECT count(*)
FROM xfactor.nyc_taxi_hudi_bad;
