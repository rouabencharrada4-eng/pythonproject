"""Stratified 70/15/15 split with an explicit data-leakage check.

Cahier des charges section 4.3: "Séparation : 70% entraînement, 15%
validation, 15% test, stratifiée, avec contrôle de la fuite de données
(pas de flux dupliqués entre ensembles)."
"""
import pandas as pd
from sklearn.model_selection import train_test_split

from pipeline.config import RANDOM_SEED, TEST_FRAC, TRAIN_FRAC, VAL_FRAC

assert abs(TRAIN_FRAC + VAL_FRAC + TEST_FRAC - 1.0) < 1e-9, "split fractions must sum to 1"


def stratified_split(df: pd.DataFrame, label_col: str):
    """Return (train, val, test) DataFrames, stratified on label_col."""
    train, temp = train_test_split(
        df,
        train_size=TRAIN_FRAC,
        stratify=df[label_col],
        random_state=RANDOM_SEED,
    )
    # temp is (val+test) = 30% of the data; split it 50/50 to get 15/15 of the original
    val, test = train_test_split(
        temp,
        train_size=VAL_FRAC / (VAL_FRAC + TEST_FRAC),
        stratify=temp[label_col],
        random_state=RANDOM_SEED,
    )
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


def _row_hashes(df: pd.DataFrame) -> set:
    """Hash each row's full content so we can check for overlap across splits.

    Uses pandas' vectorized hash_pandas_object instead of iterrows(), which
    matters on CIC-IDS2017-sized data (~2.8M rows) — iterrows() there would
    take minutes instead of seconds.
    """
    return set(pd.util.hash_pandas_object(df, index=False).tolist())


def assert_no_leakage(train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame) -> None:
    """Raise if any identical row appears in more than one split.

    This is a correctness guard, not a performance-critical path — it's
    meant to run once per dataset build, not inside a training loop.
    """
    train_h, val_h, test_h = _row_hashes(train), _row_hashes(val), _row_hashes(test)

    overlap_train_val = train_h & val_h
    overlap_train_test = train_h & test_h
    overlap_val_test = val_h & test_h

    if overlap_train_val or overlap_train_test or overlap_val_test:
        raise ValueError(
            "Data leakage detected between splits: "
            f"train/val={len(overlap_train_val)}, "
            f"train/test={len(overlap_train_test)}, "
            f"val/test={len(overlap_val_test)}"
        )
    print("[split] No leakage between train/val/test — all rows unique across splits.")