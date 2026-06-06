# Trino Validation Output

Good XTable:

```text
SELECT count(*) WHERE pickup_month = '2023-03'
3,403,619
Query footer: [3.4M rows, 43B]
```

Bad XTable:

```text
SELECT count(*) WHERE pickup_month = '2023-03'
3,403,619
Query footer: [9.38M rows, 3.59MiB]
```
