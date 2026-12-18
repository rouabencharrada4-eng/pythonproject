import os
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # saves the chart to a file without opening a window
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from xgboost import XGBClassifier

# 1. Load the data
df = pd.read_csv("data/raw/HTML_All_Features.csv")
print("Original:", df.shape, df["label"].value_counts().to_dict())

# 2. Remove duplicates BEFORE splitting
feature_cols = [c for c in df.columns if c not in ("file_name", "label")]

print("Duplicate rows:", df.duplicated(subset=feature_cols + ["label"]).sum())

# Same features but different labels would confuse the model
conflicts = df.groupby(feature_cols)["label"].nunique()
print("Feature combos with conflicting labels:", (conflicts > 1).sum())

df = df.drop_duplicates(subset=feature_cols + ["label"])
print("After removing duplicates:", df.shape, df["label"].value_counts().to_dict())

# 3. Features and label
y = df["label"]
X = df[feature_cols].select_dtypes(include="number")
print("Features used:", X.columns.tolist())

# 4. Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# 5. Train and evaluate
models = {
    "RandomForest": RandomForestClassifier(
        n_estimators=200, class_weight="balanced", random_state=42
    ),
    "XGBoost": XGBClassifier(
        n_estimators=200, eval_metric="logloss", random_state=42,
        scale_pos_weight=(y_train == 0).sum() / (y_train == 1).sum(),
    ),
}

for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print(f"\n=== {name} ===")
    print(classification_report(y_test, pred, target_names=["benign", "phishing"]))
    print(confusion_matrix(y_test, pred))

# 6. Save the final model (XGBoost) and its feature order
os.makedirs("models", exist_ok=True)
joblib.dump(models["XGBoost"], "models/phishing_xgb.joblib")
joblib.dump(X.columns.tolist(), "models/feature_columns.joblib")

# 7. Feature importance chart (XGBoost)
os.makedirs("docs", exist_ok=True)
xgb = models["XGBoost"]
pd.Series(xgb.feature_importances_, index=X.columns).sort_values().tail(15).plot.barh()
plt.title("Top 15 feature importances (XGBoost)")
plt.tight_layout()
plt.savefig("docs/feature_importance.png")
print("\nSaved model to models/phishing_xgb.joblib and chart to docs/feature_importance.png")