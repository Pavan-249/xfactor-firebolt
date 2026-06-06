# Limitations

- This covers Hudi COPY_ON_WRITE only.
- Hudi MOR is future work.
- This does not prove that XTable preserves all stats in all cases.
- This is not a benchmark.
- Firebolt is used for structured query profile inspection.
- Trino is used as second-reader validation.
- The result is layout-dependent pruning, not a general performance comparison.
- Bad physical layout caused a full-table scan even though the March predicate was selective.
