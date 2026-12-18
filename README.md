# Phishing Detection (HTML features)

Machine learning classifier that detects phishing web pages from features extracted from their HTML (script counts, forms, iframes, link statistics, entropy, URL characteristics, etc.).

## Dataset
CIC-Trap4Phish 2025 (Canadian Institute for Cybersecurity, University of New Brunswick), HTML subset: 19,997 pages, balanced (9,999 phishing / 9,998 benign), 40 extracted features.

Download: https://www.unb.ca/cic/datasets/trap4phish2025.html (Final CSV > HTML > `HTML_All_Features.csv`). Place it in `data/raw/`. The data is not stored in this repo.

License: CC BY-NC 4.0 (non-commercial, academic use, citation required).
Citation: F. Nejati et al., "CIC-Trap4Phish: A Unified Multi-Format Dataset for Phishing and Quishing Attachment Detection", arXiv:2602.09015, 2026.

## Setup
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```
python src/train_phishing.py
```
This trains Random Forest and XGBoost, prints the evaluation, saves the final model to `models/phishing_xgb.joblib` and a feature importance chart to `docs/feature_importance.png`.

## Results (20% stratified test set, 4,000 pages)

| Model | Accuracy | Phishing precision | Phishing recall | Phishing pages missed | Benign pages flagged |
|---|---|---|---|---|---|
| Random Forest | 0.94 | 0.95 | 0.94 | 127 | 106 |
| XGBoost (final) | 0.94 | 0.94 | 0.94 | 116 | 114 |

A 13-feature subset (`HTML_Top13_Features.csv`) reached 0.91 accuracy after removing 4,582 duplicate rows, so the full 40-feature set was used.

## Limitations
- The model classifies pages from their HTML features. It does not check raw URLs or emails.
- Classifying a new page requires extracting the same 40 features first (the dataset provides the extraction code).
- Pages made with the same phishing kit can be very similar across train and test sets, so real-world performance may be lower.