from pathlib import Path
import urllib.request

BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
MONTHS = ["2023-01", "2023-02", "2023-03"]

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

for month in MONTHS:
    filename = f"yellow_tripdata_{month}.parquet"
    url = f"{BASE_URL}/{filename}"
    output_path = RAW_DIR / filename

    if not output_path.exists():
        print(f"Downloading {filename}")
        urllib.request.urlretrieve(url, output_path)
