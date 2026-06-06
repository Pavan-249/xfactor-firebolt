# Results

This is not a benchmark. The checks compare pruning behaviour for the same March 2023 predicate across native Iceberg, XTable-generated Iceberg metadata for a good Hudi layout, and XTable-generated Iceberg metadata for a bad Hudi layout.

| Engine | Table | Layout | Final rows | Rows scanned |
|---|---|---|---:|---:|
| Firebolt | Native Iceberg | Good month layout | 3,403,619 | 3,403,619 |
| Firebolt | XTable Iceberg | Good month layout | 3,403,619 | 3,403,619 |
| Firebolt | XTable Iceberg | Bad mixed layout | 3,403,619 | 9,384,433 |
| Trino | XTable Iceberg | Good month layout | 3,403,619 | 3.4M |
| Trino | XTable Iceberg | Bad mixed layout | 3,403,619 | 9.38M |

## File Selection

| Table | Files listed | Files selected | Final rows | Rows scanned |
|---|---:|---:|---:|---:|
| Native Iceberg, good layout | 4 | 1 | 3,403,619 | 3,403,619 |
| XTable Iceberg, good layout | 4 | 1 | 3,403,619 | 3,403,619 |
| XTable Iceberg, bad layout | 4 | 4 | 3,403,619 | 9,384,433 |

## Conclusion

XTable preserved pruning-relevant metadata in this Hudi COW test. Bad physical layout still caused a full-table scan because every file had month bounds spanning January to April.
