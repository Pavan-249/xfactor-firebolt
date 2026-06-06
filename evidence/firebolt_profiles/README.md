# Firebolt Query Profiles

The Firebolt query profile JSON exports are intentionally expected in this folder. They are small evidence artifacts used to verify listed files, metadata pruning, rows scanned, and final rows.

If the actual profile JSON files are not committed, this README documents the expected filenames and the verified results.

Expected files:

- `native_good_march.json`
- `xtable_good_march.json`
- `xtable_bad_march.json`
- `native_full_scan.json`
- `xtable_full_scan.json`
- `xtable_bad_full_scan.json`

| Query | Rows scanned | Final rows |
|---|---:|---:|
| Native Iceberg good March | 3,403,619 | 3,403,619 |
| XTable good March | 3,403,619 | 3,403,619 |
| XTable bad March | 9,384,433 | 3,403,619 |
