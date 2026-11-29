"""Encoding and scaling, per cahier des charges section 4.3:

  "Prétraitement : encodage des variables catégorielles, normalisation
  (StandardScaler / MinMax) et sélection de features."

Everything here is fit on the TRAIN split only, then applied to
val/test with transform() — fitting on the full dataset before
splitting is a common and subtle source of leakage.
"""
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler


def encode_labels(train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame, label_col: str):
    """Fit a LabelEncoder on train labels, apply to all three splits.

    Returns the encoder too, since you'll want it later to map
    predictions back to human-readable attack names.
    """
    encoder = LabelEncoder()
    train = train.copy()
    val = val.copy()
    test = test.copy()

    train[label_col] = encoder.fit_transform(train[label_col])
    val[label_col] = encoder.transform(val[label_col])
    test[label_col] = encoder.transform(test[label_col])

    return train, val, test, encoder


def scale_features(train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame, label_col: str):
    """Fit StandardScaler on train features only, apply to all three splits."""
    feature_cols = [c for c in train.columns if c != label_col]

    scaler = StandardScaler()
    train = train.copy()
    val = val.copy()
    test = test.copy()

    train[feature_cols] = scaler.fit_transform(train[feature_cols])
    val[feature_cols] = scaler.transform(val[feature_cols])
    test[feature_cols] = scaler.transform(test[feature_cols])

    return train, val, test, scaler


def drop_low_variance_and_correlated(
    train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame, label_col: str, corr_threshold: float = 0.98
):
    """Feature selection by pairwise correlation, computed on train only.

    When two features correlate above corr_threshold, drop the second
    one — CIC-IDS2017 has several near-duplicate flow features (e.g.
    Fwd/Bwd packet length mean vs std pairs) that add noise without
    adding information.
    """
    feature_cols = [c for c in train.columns if c != label_col]
    corr_matrix = train[feature_cols].corr().abs()

    to_drop = set()
    for i, col_i in enumerate(feature_cols):
        if col_i in to_drop:
            continue
        for col_j in feature_cols[i + 1 :]:
            if col_j in to_drop:
                continue
            if corr_matrix.loc[col_i, col_j] > corr_threshold:
                to_drop.add(col_j)

    if to_drop:
        train = train.drop(columns=list(to_drop))
        val = val.drop(columns=list(to_drop))
        test = test.drop(columns=list(to_drop))
    print(f"[preprocess] Dropped {len(to_drop)} highly-correlated feature(s): {sorted(to_drop)}")

    return train, val, test