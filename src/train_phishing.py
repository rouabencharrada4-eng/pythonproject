import os
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # lets it save the chart without opening a window
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from xgboost import XGBClassifier

df = pd.read_csv("data/raw/HTML_Top13_Features.csv")
print(df.shape, df["label"].value_counts().to_dict())

# Sanity check: duplicates could inflate the scores
print("Duplicate rows:", df.drop(columns=["file_name"]).duplicated().sum())

y = df["label"]
X = df.drop(columns=["label"]).select_dtypes(include="number")
print("Features used:", X.columns.tolist())

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

models = {
    "RandomForest": RandomForestClassifier(n_estimators=200, random_state=42),
    "XGBoost": XGBClassifier(n_estimators=200, eval_metric="logloss", random_state=42),
}

for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print(f"\n=== {name} ===")
    print(classification_report(y_test, pred, target_names=["benign", "phishing"]))
    print(confusion_matrix(y_test, pred))

# Save the trained Random Forest
os.makedirs("models", exist_ok=True)
joblib.dump(models["RandomForest"], "models/phishing_rf.joblib")

# Feature importance chart
os.makedirs("docs", exist_ok=True)
rf = models["RandomForest"]
pd.Series(rf.feature_importances_, index=X.columns).sort_values().plot.barh()
plt.tight_layout()
plt.savefig("docs/feature_importance.png")