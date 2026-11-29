"""Cleaning steps, per cahier des charges section 4.3:

  "Nettoyage : suppression des doublons, des valeurs manquantes ou
  infinies et des colonnes constantes."
"""
import re
from pathlib import Path

import pandas as pd


def load_and_concat_csvs(csv_dir: Path, label_col: str) -> pd.DataFrame:
    """Load every CSV under csv_dir and concatenate them into one frame.

    CIC-IDS2017 ships as one CSV per day/attack scenario with slightly
    inconsistent column name whitespace (e.g. ' Label' vs 'Label'), so
    we normalize column names before concatenating.
    """
    csv_paths = sorted(Path(csv_dir).rglob("*.csv"))
    if not csv_paths:
        raise FileNotFoundError(f"No CSV files found under {csv_dir}")

    frames = []
    for path in csv_paths:
        df = pd.read_csv(path, low_memory=False, encoding="latin1")
        df.columns = [c.strip() for c in df.columns]
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    if label_col not in combined.columns:
        raise KeyError(
            f"Expected label column '{label_col}' not found. "
            f"Available columns: {list(combined.columns)[:10]}..."
        )
    return combined


def normalize_labels(df: pd.DataFrame, label_col: str) -> pd.DataFrame:
    """Fix a known CIC-IDS2017 encoding bug: the three 'Web Attack' labels
    contain a corrupted separator character (mojibake from the original
    CSV's encoding, made worse by our latin1 read). Harmless for training,
    but ugly in reports/dashboards, so normalize to a clean '-' separator.
    No-op on datasets without this label pattern (e.g. phishing).
    """
    def _clean(label):
        label = str(label).strip()
        m = re.match(r"^Web Attack.*(Brute Force|XSS|Sql Injection)$", label, re.IGNORECASE)
        if m:
            attack_type = m.group(1)
            if attack_type.lower() == "sql injection":
                attack_type = "SQL Injection"
            return f"Web Attack - {attack_type}"
        return label

    df = df.copy()
    df[label_col] = df[label_col].apply(_clean)
    return df


def clean_dataframe(df: pd.DataFrame, label_col: str) -> pd.DataFrame:
    """Remove duplicates, inf/NaN rows, and constant feature columns.

    Order matters: replace inf -> drop NaN -> dedupe -> drop constants.
    Dropping constants last means a column that only became constant
    after removing bad rows is still caught.
    """
    before = len(df)

    df = df.replace([float("inf"), float("-inf")], pd.NA)
    df = df.dropna(axis=0, how="any")

    df = df.drop_duplicates()

    feature_cols = [c for c in df.columns if c != label_col]
    constant_cols = [c for c in feature_cols if df[c].nunique(dropna=False) <= 1]
    if constant_cols:
        df = df.drop(columns=constant_cols)

    after = len(df)
    print(
        f"[clean] {before} -> {after} rows "
        f"({before - after} dropped), {len(constant_cols)} constant column(s) removed"
    )
    return df