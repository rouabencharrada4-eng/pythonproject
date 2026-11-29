"""Run the full pipeline: load -> clean -> split -> preprocess -> save.

Usage:
  python -m pipeline.build_dataset --dataset cicids
  python -m pipeline.build_dataset --dataset phishing

This writes train.csv / val.csv / test.csv (already encoded and
scaled) under data/processed/<dataset>/, plus a train_raw.csv kept
unscaled/unencoded for reference and for the Autoencoder notebook,
which needs to filter to BENIGN-only traffic itself (see note below).
"""
import json
import joblib
import argparse

from pipeline.balance import compute_class_weights
from pipeline.clean import clean_dataframe, load_and_concat_csvs, normalize_labels
from pipeline.config import (
    CICIDS_LABEL_COL,
    CICIDS_PROCESSED_DIR,
    CICIDS_RAW_DIR,
    PHISHING_LABEL_COL,
    PHISHING_PROCESSED_DIR,
    PHISHING_RAW_DIR,
)
from pipeline.preprocess import drop_low_variance_and_correlated, encode_labels, scale_features
from pipeline.split import assert_no_leakage, stratified_split

DATASETS = {
    "cicids": dict(raw_dir=CICIDS_RAW_DIR, out_dir=CICIDS_PROCESSED_DIR, label_col=CICIDS_LABEL_COL),
    "phishing": dict(raw_dir=PHISHING_RAW_DIR, out_dir=PHISHING_PROCESSED_DIR, label_col=PHISHING_LABEL_COL),
}


def run(dataset_key: str) -> None:
    cfg = DATASETS[dataset_key]
    raw_dir, out_dir, label_col = cfg["raw_dir"], cfg["out_dir"], cfg["label_col"]

    print(f"[*] Loading raw CSVs from {raw_dir} ...")
    df = load_and_concat_csvs(raw_dir, label_col)
    if "Index" in df.columns:
        df = df.drop(columns=["Index"])
        print("[*] Dropped 'Index' column (row id, not a real feature)")
    print(f"[*] Loaded {len(df)} rows, {len(df.columns)} columns")

    df = normalize_labels(df, label_col)
    df = clean_dataframe(df, label_col)

    train, val, test = stratified_split(df, label_col)
    assert_no_leakage(train, val, test)

    # Keep an unscaled/unencoded copy of train for the Autoencoder notebook,
    # which trains only on BENIGN/legitimate rows and may want raw units.
    out_dir.mkdir(parents=True, exist_ok=True)
    train.to_csv(out_dir / "train_raw.csv", index=False)

    train, val, test = drop_low_variance_and_correlated(train, val, test, label_col)
    train, val, test, encoder = encode_labels(train, val, test, label_col)
    train, val, test, scaler = scale_features(train, val, test, label_col)

    train.to_csv(out_dir / "train.csv", index=False)
    val.to_csv(out_dir / "val.csv", index=False)
    test.to_csv(out_dir / "test.csv", index=False)
        # Persist the fitted encoder/scaler so notebooks and the future API can
    # decode predictions and scale new/live traffic identically, instead of
    # re-fitting (which would silently produce a different mapping).
    joblib.dump(encoder, out_dir / "label_encoder.joblib")
    joblib.dump(scaler, out_dir / "scaler.joblib")
    label_map = {int(i): cls for i, cls in enumerate(encoder.classes_)}
    with open(out_dir / "label_classes.json", "w", encoding="utf-8") as f:
        json.dump(label_map, f, indent=2, ensure_ascii=False)

    weights = compute_class_weights(train, label_col)
    print(f"[*] Class weights (for model class_weight= param): {weights}")
    print(f"[*] Label classes, in encoder order: {list(encoder.classes_)}")
    print(f"[*] Saved train/val/test to {out_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=list(DATASETS), required=True)
    args = parser.parse_args()
    run(args.dataset)