# %% [markdown]
# # 01 - Supervised models: baselines, Random Forest, XGBoost
#
# Cahier des charges section 4.4.A: train Decision Tree / Logistic
# Regression as baselines, then Random Forest and XGBoost, and compare
# them on Accuracy, Precision, Recall, F1, False Positive Rate and
# detection time (section 4.5).
#
# This file uses "# %%" cell markers (Jupytext/VS Code "percent"
# format) - open it in VS Code's Python extension and each "# %%" runs
# as its own interactive cell, same experience as a notebook, no .ipynb
# JSON to hand-edit.

# %%
import json
import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.preprocessing import label_binarize
from sklearn.tree import DecisionTreeClassifier
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

# %%
DATA_DIR = Path("../../data/processed/cicids2017")
MODELS_DIR = Path("../../src/models")
REPORT_DIR = Path("../../docs/report/figures")
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

LABEL_COL = "Label"

train = pd.read_csv(DATA_DIR / "train.csv")
val = pd.read_csv(DATA_DIR / "val.csv")
test = pd.read_csv(DATA_DIR / "test.csv")

with open(DATA_DIR / "label_classes.json", encoding="utf-8") as f:
    label_map = {int(k): v for k, v in json.load(f).items()}
class_names = [label_map[i] for i in sorted(label_map)]

X_train, y_train = train.drop(columns=[LABEL_COL]), train[LABEL_COL]
X_val, y_val = val.drop(columns=[LABEL_COL]), val[LABEL_COL]
X_test, y_test = test.drop(columns=[LABEL_COL]), test[LABEL_COL]

print(f"Train: {X_train.shape}, Val: {X_val.shape}, Test: {X_test.shape}")
print(f"Classes: {class_names}")

# %%
def false_positive_rate(y_true, y_pred, benign_label: int) -> float:
    """FPR = benign traffic wrongly flagged as an attack, over all benign traffic."""
    benign_mask = y_true == benign_label
    if benign_mask.sum() == 0:
        return float("nan")
    false_alarms = (y_pred[benign_mask] != benign_label).sum()
    return false_alarms / benign_mask.sum()


def evaluate_model(name, model, X, y_true, benign_label: int) -> dict:
    """Per the cahier des charges 4.5: Accuracy, Precision, Recall, F1,
    FPR and Detection Time, computed globally (macro-average)."""
    start = time.perf_counter()
    y_pred = model.predict(X)
    elapsed = time.perf_counter() - start
    per_sample_ms = (elapsed / len(X)) * 1000

    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    accuracy = (y_pred == y_true).mean()
    fpr = false_positive_rate(y_true.to_numpy(), y_pred, benign_label)

    print(
        f"[{name}] acc={accuracy:.4f} macro_precision={precision:.4f} "
        f"macro_recall={recall:.4f} macro_f1={f1:.4f} FPR={fpr:.4f} "
        f"detection_time={per_sample_ms:.4f} ms/sample"
    )
    return dict(
        model=name, accuracy=accuracy, precision=precision, recall=recall,
        f1=f1, fpr=fpr, detection_time_ms=per_sample_ms, y_pred=y_pred,
    )


BENIGN_LABEL = [i for i, name in label_map.items() if name == "BENIGN"][0]

# %% [markdown]
# ## Baselines: Decision Tree and Logistic Regression

# %%
dt = DecisionTreeClassifier(class_weight="balanced", random_state=42, max_depth=20)
dt.fit(X_train, y_train)

lr = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
lr.fit(X_train, y_train)

# %% [markdown]
# ## Random Forest

# %%
rf = RandomForestClassifier(
    n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1
)
rf.fit(X_train, y_train)

# %% [markdown]
# ## XGBoost
#
# XGBClassifier has no class_weight= param, so imbalance is handled via
# per-sample weights instead (equivalent effect to class_weight="balanced").

# %%
sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)
xgb = XGBClassifier(
    n_estimators=300, max_depth=8, learning_rate=0.1, random_state=42,
    eval_metric="mlogloss", n_jobs=-1,
)
xgb.fit(X_train, y_train, sample_weight=sample_weights)

# %% [markdown]
# ## Comparison on the validation set

# %%
results = []
for name, model in [
    ("Decision Tree", dt), ("Logistic Regression", lr),
    ("Random Forest", rf), ("XGBoost", xgb),
]:
    results.append(evaluate_model(name, model, X_val, y_val, BENIGN_LABEL))

comparison = pd.DataFrame(results).drop(columns=["y_pred"])
comparison = comparison.sort_values("f1", ascending=False)
print("\n=== Comparison (validation set) ===")
print(comparison.to_string(index=False))
comparison.to_csv(REPORT_DIR / "model_comparison_val.csv", index=False)

# %% [markdown]
# ## Confusion matrix - best model by macro F1

# %%
best_name = comparison.iloc[0]["model"]
best_model = {"Decision Tree": dt, "Logistic Regression": lr,
              "Random Forest": rf, "XGBoost": xgb}[best_name]

y_pred_best = best_model.predict(X_val)
cm = confusion_matrix(y_val, y_pred_best, labels=sorted(label_map))
fig, ax = plt.subplots(figsize=(10, 10))
ConfusionMatrixDisplay(cm, display_labels=class_names).plot(
    ax=ax, xticks_rotation=90, cmap="Blues", colorbar=False
)
ax.set_title(f"Confusion matrix - {best_name} (validation set)")
plt.tight_layout()
plt.savefig(REPORT_DIR / "confusion_matrix_best_model.png", dpi=150)
plt.show()

# %% [markdown]
# ## Save trained models for the ensemble notebook and the API

# %%
joblib.dump(dt, MODELS_DIR / "decision_tree.joblib")
joblib.dump(lr, MODELS_DIR / "logistic_regression.joblib")
joblib.dump(rf, MODELS_DIR / "random_forest.joblib")
joblib.dump(xgb, MODELS_DIR / "xgboost.joblib")
print(f"Saved 4 trained models to {MODELS_DIR}")