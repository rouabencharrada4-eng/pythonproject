"""Download CIC-IDS2017 from Kaggle.

One-time setup (do this once, not part of the pipeline run):
  1. pip install kaggle
  2. Create a Kaggle API token: kaggle.com -> Account -> Create New Token
  3. Put the downloaded kaggle.json at:
       Windows: C:\\Users\\<you>\\.kaggle\\kaggle.json
       Linux/Mac: ~/.kaggle/kaggle.json

Usage:
  python -m pipeline.download_cicids
"""
import zipfile

from pipeline.config import CICIDS_RAW_DIR

# Dataset slug for the Kaggle mirror of CIC-IDS2017.
# If this slug 404s, search Kaggle for "CIC-IDS2017" and swap it in —
# there are a couple of differently-named mirrors of the same CSVs.
KAGGLE_DATASET = "cicdataset/cicids2017"


def main() -> None:
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError as exc:
        raise SystemExit(
            "kaggle package not installed. Run: pip install kaggle"
        ) from exc

    CICIDS_RAW_DIR.mkdir(parents=True, exist_ok=True)

    api = KaggleApi()
    api.authenticate()

    print(f"[*] Downloading {KAGGLE_DATASET} to {CICIDS_RAW_DIR} ...")
    api.dataset_download_files(KAGGLE_DATASET, path=str(CICIDS_RAW_DIR), unzip=False)

    zips = list(CICIDS_RAW_DIR.glob("*.zip"))
    for z in zips:
        print(f"[*] Extracting {z.name} ...")
        with zipfile.ZipFile(z) as zf:
            zf.extractall(CICIDS_RAW_DIR)

    csvs = list(CICIDS_RAW_DIR.rglob("*.csv"))
    print(f"[*] Done. {len(csvs)} CSV file(s) found under {CICIDS_RAW_DIR}")


if __name__ == "__main__":
    main()