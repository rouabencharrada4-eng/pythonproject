# Phishing Detection from HTML Features

## 1. Introduction
This project builds a machine learning classifier that detects phishing web pages from features extracted from their HTML. The goal is to separate phishing pages from benign pages using supervised, unsupervised and ensemble methods.

## 2. Dataset
CIC-Trap4Phish 2025 (Canadian Institute for Cybersecurity, University of New Brunswick), HTML subset: 19,997 pages (9,999 phishing, 9,998 benign), 40 static features per page (script counts, forms, iframes, link statistics, entropy, URL characteristics). The data was already cleaned and labelled (0 = benign, 1 = malicious). License: CC BY-NC 4.0.

Citation: F. Nejati et al., "CIC-Trap4Phish: A Unified Multi-Format Dataset for Phishing and Quishing Attachment Detection", arXiv:2602.09015, 2026.

## 3. Preprocessing
- The ID column (file name) was removed, leaving 40 numeric features.
- Data split: 80% train, 20% test, stratified by label, fixed random seed.
- The full 40-feature file contains no duplicate rows and no missing values.
- The reduced 13-feature file contained 4,582 duplicate rows (about 23%), because different pages look identical when only 13 numbers describe them. After removing them, accuracy dropped from about 0.94 to 0.91, so the 40-feature set was chosen.

## 4. Supervised learning
Models: Logistic Regression, Random Forest, XGBoost (200 trees each for the tree models).

| Model | Accuracy | Phishing precision | Phishing recall | F1 |
|---|---|---|---|---|
| Logistic Regression | 0.821 | 0.786 | 0.881 | 0.831 |
| Random Forest | 0.939 | 0.945 | 0.932 | 0.939 |
| XGBoost | 0.944 | 0.946 | 0.942 | 0.944 |

(Copy the exact values from the table in the supervised notebook.)

XGBoost confusion matrix on the 4,000 test pages: 1,892 benign correct, 108 benign flagged as phishing, 116 phishing missed, 1,884 phishing correct.

Logistic Regression performed clearly worse, which indicates a non-linear decision boundary.

## 5. Feature analysis
![Feature importance](feature_importance.png)

The most important feature was `url_punct_char_count`. Benign pages had a median of 880 URL punctuation characters versus 90 for phishing pages, which likely reflects that legitimate sites contain many more links than typical phishing pages. Removing this feature did not reduce accuracy (0.94 in both cases), so the model relies on several correlated signals rather than one. Other important features were `mailto_link_count`, `form_count`, `tag_count`, `embedded_js_count` and `hidden_iframe_count`.

## 6. Ensemble methods
Soft voting and stacking of Logistic Regression, Random Forest and XGBoost reached accuracy between 0.939 and 0.943, no better than XGBoost alone (0.944). The differences are within the noise of a 4,000-sample test set, so XGBoost was kept as the final model for its simplicity and speed.

## 7. Unsupervised learning
Labels were ignored during training. Features were log-transformed (to reduce the effect of extreme outliers) and standardized.

**KMeans (2 clusters).**

| | Cluster 0 | Cluster 1 |
|---|---|---|
| Benign | 1,660 | 8,338 |
| Phishing | 5,842 | 4,157 |

Cluster 0 is mostly phishing (78%) and cluster 1 is mostly benign (67%). Agreement with the true labels was 0.709 and the adjusted Rand index was 0.175. The clusters therefore capture some real structure (well above the 0.5 expected by chance), but they match the true classes only loosely. Benign pages were grouped more reliably (83% in the benign-dominated cluster) than phishing pages (58%).

**PCA.** The first two principal components explain 39.7% and 6.9% of the variance (46.6% in total), so a 2D projection shows only part of the structure of the 40 features.

**Isolation Forest.** Treating detected anomalies as phishing gave 0.53 accuracy and 0.53 precision and recall for both classes, which is close to random guessing. This is expected: anomaly detection assumes the target class is rare, whereas phishing pages make up half of this dataset and are not clearly outliers.

**Comparison.** Supervised XGBoost reached 0.944 accuracy, compared with 0.709 for KMeans and 0.53 for Isolation Forest. The labels provide information that the features alone do not make obvious, so supervised learning is clearly the better approach for this task.

## 8. Limitations
- The model classifies pages from their HTML features only. It does not check raw URLs or emails.
- Classifying a new page requires extracting the same 40 features first (the dataset provides the extraction code).
- Many features relate to page size and link volume, so small benign pages or large phishing pages may be misclassified.
- Pages made with the same phishing kit can be very similar across the train and test sets, so real-world performance may be lower than reported.

## 9. Conclusion
XGBoost on the 40 HTML features detects phishing pages with about 94% accuracy and recall. Ensembles gave no meaningful gain over XGBoost, and unsupervised methods were much weaker (KMeans 71% agreement with the labels, Isolation Forest about chance level).

## 10. How to reproduce