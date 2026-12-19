import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from xgboost import XGBClassifier

df = pd.read_csv("data/raw/HTML_All_Features.csv")
y = df["label"]
X = df.drop(columns=["label"]).select_dtypes(include="number")
# 1. How does the feature differ between classes?
print(df.groupby("label")["url_punct_char_count"].describe())

# 2. How much does the model suffer without it?
X2 = X.drop(columns=["url_punct_char_count"])
X_train, X_test, y_train, y_test = train_test_split(
    X2, y, test_size=0.2, stratify=y, random_state=42
)
model = XGBClassifier(n_estimators=200, eval_metric="logloss", random_state=42)
model.fit(X_train, y_train)
print(classification_report(y_test, model.predict(X_test), target_names=["benign", "phishing"]))