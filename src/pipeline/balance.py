"""Class imbalance handling, per cahier des charges section 4.3:

  "Gestion du déséquilibre des classes : pondération des classes,
  sous-échantillonnage du trafic normal ou SMOTE sur l'ensemble
  d'entraînement uniquement."

SMOTE/undersampling must only ever touch the train split — applying it
before splitting, or to val/test, would let synthetic or resampled
points leak information across the splits and inflate metrics.
"""
import numpy as np
import pandas as pd
from sklearn.utils.class_weight import compute_class_weight


def compute_class_weights(train: pd.DataFrame, label_col: str) -> dict:
    """Return {class_label: weight} for use in a model's class_weight param."""
    classes = np.array(sorted(train[label_col].unique()))
    weights = compute_class_weight(class_weight="balanced", classes=classes, y=train[label_col])
    return dict(zip(classes.tolist(), weights.tolist()))


def apply_smote(train: pd.DataFrame, label_col: str, random_state: int = 42) -> pd.DataFrame:
    """Oversample minority classes in the TRAIN split only, via SMOTE."""
    try:
        from imblearn.over_sampling import SMOTE
    except ImportError as exc:
        raise SystemExit("imbalanced-learn not installed. Run: pip install imbalanced-learn") from exc

    X = train.drop(columns=[label_col])
    y = train[label_col]

    smote = SMOTE(random_state=random_state)
    X_res, y_res = smote.fit_resample(X, y)

    resampled = X_res.copy()
    resampled[label_col] = y_res
    print(f"[balance] SMOTE: {len(train)} -> {len(resampled)} train rows")
    return resampled


def undersample_majority(train: pd.DataFrame, label_col: str, majority_class, random_state: int = 42) -> pd.DataFrame:
    """Undersample one majority class (typically 'BENIGN') down to the
    size of the next-largest class, instead of oversampling everything else.
    """
    counts = train[label_col].value_counts()
    if majority_class not in counts.index:
        raise ValueError(f"{majority_class!r} not found in label column")

    target_size = counts.drop(majority_class).max()
    majority_rows = train[train[label_col] == majority_class]
    other_rows = train[train[label_col] != majority_class]

    if len(majority_rows) > target_size:
        majority_rows = majority_rows.sample(n=target_size, random_state=random_state)

    result = pd.concat([majority_rows, other_rows], ignore_index=True)
    print(f"[balance] Undersampled {majority_class!r}: {counts[majority_class]} -> {len(majority_rows)} rows")
    return result