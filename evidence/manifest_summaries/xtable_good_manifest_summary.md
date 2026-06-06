# XTable Good Layout Manifest Summary

Good XTable metadata path:

`s3://xfactor-firebolt-bucket/xfactor/xtable/nyc_taxi_hudi/metadata/v3.metadata.json`

The table uses `pickup_month` identity partitioning.

| File month | Lower bound | Upper bound | Rows |
|---|---|---|---:|
| 2023-01 | 2023-01 | 2023-01 | 3,066,726 |
| 2023-02 | 2023-02 | 2023-02 | 2,914,003 |
| 2023-03 | 2023-03 | 2023-03 | 3,403,619 |
| 2023-04 | 2023-04 | 2023-04 | 85 |

For the March predicate, one of four files is selected.
