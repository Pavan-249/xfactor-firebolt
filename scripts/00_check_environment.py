import importlib.metadata
import os
from pathlib import Path
import pyarrow.parquet as pq

RAW_DIR = Path("data/raw")
NORMALIZED_DIR = Path("data/normalized")


def package_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


print("Python packages")
print("pyspark:", package_version("pyspark"))
print("pyarrow:", package_version("pyarrow"))

print("\nPaths")
print("Raw data:", RAW_DIR, "found" if RAW_DIR.exists() else "missing")
print("Normalised data:", NORMALIZED_DIR, "found" if NORMALIZED_DIR.exists() else "missing")

print("\nS3 environment")
for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION"):
    print(f"{name}:", "set" if os.getenv(name) else "missing")

print("\nRaw schemas")
files = sorted(RAW_DIR.glob("yellow_tripdata_*.parquet"))
if not files:
    print(f"No raw files found in {RAW_DIR}")

for path in files:
    print("=" * 80)
    print(path)
    schema = pq.read_schema(path)
    print(schema)
