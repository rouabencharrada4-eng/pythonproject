"""Shared paths and constants for the dataset pipeline.

Keeping these in one place means every script (download, clean, split,
balance) agrees on where files live and how the splits are defined, so
a change here (e.g. a different random seed) propagates everywhere.
"""
from pathlib import Path

# Repo root is three levels up from this file: src/pipeline/config.py
REPO_ROOT = Path(__file__).resolve().parents[2]

DATA_RAW = REPO_ROOT / "data" / "raw"
DATA_PROCESSED = REPO_ROOT / "data" / "processed"
DATA_SYNTHETIC = REPO_ROOT / "data" / "synthetic"

CICIDS_RAW_DIR = DATA_RAW / "cicids2017"
PHISHING_RAW_DIR = DATA_RAW / "phishing"

CICIDS_PROCESSED_DIR = DATA_PROCESSED / "cicids2017"
PHISHING_PROCESSED_DIR = DATA_PROCESSED / "phishing"

RANDOM_SEED = 42

# 70 / 15 / 15 stratified split, per the cahier des charges (section 4.3)
TRAIN_FRAC = 0.70
VAL_FRAC = 0.15
TEST_FRAC = 0.15

# CIC-IDS2017 label column has a leading space in the original CSVs
CICIDS_LABEL_COL = "Label"
PHISHING_LABEL_COL = "Result"