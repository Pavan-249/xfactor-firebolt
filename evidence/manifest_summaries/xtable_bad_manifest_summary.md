# XTable Bad Layout Manifest Summary

Bad XTable metadata path:

`s3://xfactor-firebolt-bucket/xfactor/bad_layout/nyc_taxi_hudi_bad/metadata/v3.metadata.json`

The table uses `layout_bucket=all` partitioning. All four files have `pickup_month` lower bound `2023-01` and upper bound `2023-04`.

| Layout bucket | Rows |
|---|---:|
| all | 2,346,107 |
| all | 2,346,108 |
| all | 2,346,109 |
| all | 2,346,109 |

For the March predicate, all four files are selected and 9,384,433 rows are scanned.
