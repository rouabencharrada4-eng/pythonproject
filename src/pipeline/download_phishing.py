"""Download the UCI/Kaggle Phishing Websites Dataset.

Same one-time Kaggle API setup as download_cicids.py — see that file's
docstring if you haven't configured kaggle.json yet.

Usage:
  python -m pipeline.download_phishing
"""
import zipfile

from pipeline.config import PHISHING_RAW_DIR

KAGGLE_DATASET = "eswarchandt/phishing-website-detector"


def main() -> None:
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError as exc:
        raise SystemExit(
            "kaggle package not installed. Run: pip install kaggle"
        ) from exc

    PHISHING_RAW_DIR.mkdir(parents=True, exist_ok=True)

    api = KaggleApi()
    api.authenticate()

    print(f"[*] Downloading {KAGGLE_DATASET} to {PHISHING_RAW_DIR} ...")
    api.dataset_download_files(KAGGLE_DATASET, path=str(PHISHING_RAW_DIR), unzip=False)

    zips = list(PHISHING_RAW_DIR.glob("*.zip"))
    for z in zips:
        print(f"[*] Extracting {z.name} ...")
        with zipfile.ZipFile(z) as zf:
            zf.extractall(PHISHING_RAW_DIR)

    csvs = list(PHISHING_RAW_DIR.rglob("*.csv"))
    print(f"[*] Done. {len(csvs)} CSV file(s) found under {PHISHING_RAW_DIR}")


if __name__ == "__main__":
    main()