# Bernoulli Naive Bayes - Fake Job Posting Detection
# pip install kagglehub numpy pandas scipy scikit-learn
import os
import time
import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import BernoulliNB
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score, precision_recall_curve,
    confusion_matrix, classification_report
)

# ==========================================
# 1. AUTOMATICALLY DOWNLOAD DATASET
# ==========================================
csv_file = "fake_job_postings.csv"
if not os.path.exists(csv_file):
    import kagglehub
    print("Downloading dataset via kagglehub...")
    dataset_path = kagglehub.dataset_download("shivamb/real-or-fake-fake-jobposting-prediction")
    csv_file = os.path.join(dataset_path, csv_file)

print(csv_file)
df = pd.read_csv(csv_file)
print(f"Dataset loaded successfully: {df.shape[0]} rows, {df.shape[1]} columns\n")

# ==========================================
# 2. FEATURE ENGINEERING (TEXT + BINARY FLAGS)
# ==========================================
text_cols = ["title", "company_profile", "description", "requirements", "benefits"]
df[text_cols] = df[text_cols].fillna("")

df["full_text"] = (
    df["title"] + " " +
    df["company_profile"] + " " +
    df["description"] + " " +
    df["requirements"] + " " +
    df["benefits"]
)

df["has_salary"] = df["salary_range"].notnull().astype(int)
binary_cols = ["telecommuting", "has_company_logo", "has_questions", "has_salary"]

X_text = df["full_text"]
X_meta = df[binary_cols].fillna(0).astype(int).values
y = df["fraudulent"]  # 0 = Real, 1 = Fake

# ==========================================
# 3. STRATIFIED TRAIN-TEST SPLIT
# ==========================================
# Keep 20% of the data for final testing.
X_text_train, X_text_test, X_meta_train, X_meta_test, y_train, y_test = train_test_split(
    X_text, X_meta, y, test_size=0.2, random_state=42, stratify=y
)

# Use 20% of the remaining data to select the best settings.
X_text_train, X_text_val, X_meta_train, X_meta_val, y_train, y_val = train_test_split(
    X_text_train, X_meta_train, y_train, test_size=0.2, random_state=42, stratify=y_train
)

print("Training records   :", len(y_train))
print("Validation records :", len(y_val))
print("Testing records    :", len(y_test))

# ==========================================
# 4. BINARY TEXT VECTORIZATION (0/1 PRESENCE)
# ==========================================
# Try three vocabulary sizes and three smoothing values.
vectorizer_settings = [(1, 5000), (3, 50000), (2, None)]
alpha_values = [0.01, 0.1, 1.0]
minimum_recall = 0.80
best_f1 = -1
start_time = time.perf_counter()

for min_df, max_features in vectorizer_settings:
    vectorizer = CountVectorizer(
        binary=True,
        stop_words="english",
        min_df=min_df,
        max_features=max_features,
        ngram_range=(1, 2),
        dtype=np.int32
    )

    X_text_train_bin = vectorizer.fit_transform(X_text_train)
    X_text_val_bin = vectorizer.transform(X_text_val)

    X_train_final = hstack([X_text_train_bin, csr_matrix(X_meta_train)], format="csr")
    X_val_final = hstack([X_text_val_bin, csr_matrix(X_meta_val)], format="csr")

    # ==========================================
    # 5. TRAIN BERNOULLI NAIVE BAYES
    # ==========================================
    for alpha in alpha_values:
        model = BernoulliNB(alpha=alpha, binarize=None)
        model.fit(X_train_final, y_train)

        # Different predictions can round to the same probability of 100%.
        # Use log odds = log P(Fake) - log P(Real) to compare them.
        val_log_prob = model.predict_log_proba(X_val_final)
        val_scores = val_log_prob[:, 1] - val_log_prob[:, 0]

        precisions, recalls, thresholds = precision_recall_curve(y_val, val_scores)

        # The last precision and recall values have no corresponding threshold.
        precisions = precisions[:-1]
        recalls = recalls[:-1]
        f1_scores = 2 * precisions * recalls / np.maximum(precisions + recalls, 1e-15)

        # Choose the highest F1 among thresholds meeting the validation recall target.
        valid_indexes = np.where(recalls >= minimum_recall)[0]
        best_index = valid_indexes[np.argmax(f1_scores[valid_indexes])]
        val_f1 = f1_scores[best_index]

        print(f"Features: {X_train_final.shape[1]}, Alpha: {alpha}, Validation F1: {val_f1:.2%}")

        if val_f1 > best_f1:
            best_f1 = val_f1
            best_model = model
            best_vectorizer = vectorizer
            best_threshold = thresholds[best_index]
            best_X_train = X_train_final

            # Optional threshold for catching at least 95% of validation scams.
            sensitive_indexes = np.where(recalls >= 0.95)[0]
            sensitive_index = sensitive_indexes[np.argmax(f1_scores[sensitive_indexes])]
            high_recall_threshold = thresholds[sensitive_index]

training_time = time.perf_counter() - start_time
model = best_model
vectorizer = best_vectorizer
X_train_final = best_X_train
threshold = best_threshold  # Change to high_recall_threshold to flag more jobs.

# ==========================================
# 6. ALGORITHM EFFICIENCY & ACCURACY CHECKS
# ==========================================
start_time = time.perf_counter()
X_text_test_bin = vectorizer.transform(X_text_test)
X_test_final = hstack([X_text_test_bin, csr_matrix(X_meta_test)], format="csr")

test_log_prob = model.predict_log_proba(X_test_final)
test_scores = test_log_prob[:, 1] - test_log_prob[:, 0]
y_test_pred = (test_scores >= threshold).astype(int)
prediction_time = time.perf_counter() - start_time

train_log_prob = model.predict_log_proba(X_train_final)
train_scores = train_log_prob[:, 1] - train_log_prob[:, 0]
y_train_pred = (train_scores >= threshold).astype(int)

train_acc = accuracy_score(y_train, y_train_pred)
test_acc = accuracy_score(y_test, y_test_pred)
bal_acc = balanced_accuracy_score(y_test, y_test_pred)
precision = precision_score(y_test, y_test_pred, zero_division=0)
recall = recall_score(y_test, y_test_pred)
f1 = f1_score(y_test, y_test_pred)
roc_auc = roc_auc_score(y_test, test_scores)
average_precision = average_precision_score(y_test, test_scores)

tn, fp, fn, tp = confusion_matrix(y_test, y_test_pred).ravel()
specificity = tn / (tn + fp)
fpr = fp / (fp + tn)

print("=" * 60)
print("       ALGORITHM EFFICIENCY & ACCURACY REPORT")
print("=" * 60)
print(f"Selected Alpha                   : {model.alpha}")
print(f"Total Features                   : {X_train_final.shape[1]}")
print(f"Decision Threshold (Log Odds)    : {threshold:.4f}")
print("1. COMPUTATIONAL SPEED (EFFICIENCY):")
print(f"   - Training & Tuning Time        : {training_time:.2f} seconds")
print(f"   - Test Features & Prediction    : {prediction_time:.2f} seconds")
print("2. ACCURACY & OVERFITTING CHECK:")
print(f"   - Training Accuracy             : {train_acc:.2%}")
print(f"   - Testing Accuracy              : {test_acc:.2%}")
print(f"   - Balanced Accuracy             : {bal_acc:.2%}")
print(f"   - Train - Test Gap              : {(train_acc - test_acc) * 100:.2f} percentage points")
print("3. FRAUD DETECTION EFFECTIVENESS (CLASS 1 METRICS):")
print(f"   - Precision (Flagged truly fake): {precision:.2%}")
print(f"   - Recall / Sensitivity (Caught) : {recall:.2%}")
print(f"   - Specificity (Real jobs passed): {specificity:.2%}")
print(f"   - F1-Score                      : {f1:.2%}")
print(f"   - ROC-AUC Score                 : {roc_auc:.4f}")
print(f"   - Average Precision             : {average_precision:.4f}")
print("4. CONFUSION MATRIX BREAKDOWN:")
print(f"   - True Negatives (Real -> Real) : {tn}")
print(f"   - False Positives (False Alarms): {fp} (FPR: {fpr:.2%})")
print(f"   - False Negatives (Missed Scams): {fn}")
print(f"   - True Positives (Caught Scams) : {tp}")
print("=" * 60)
print("\n--- Detailed Sklearn Classification Report ---")
print(classification_report(y_test, y_test_pred, target_names=["Real (0)", "Fake (1)"], digits=4))

print("\n--- High Recall Option ---")
print(f"Log Odds Threshold: {high_recall_threshold:.4f}")
y_sensitive_pred = (test_scores >= high_recall_threshold).astype(int)
print(classification_report(y_test, y_sensitive_pred, target_names=["Real (0)", "Fake (1)"], digits=4))
print(confusion_matrix(y_test, y_sensitive_pred))

# Exclude test postings whose five text fields appeared in training or validation.
text_keys = pd.util.hash_pandas_object(df[text_cols], index=False)
seen_keys = text_keys.loc[y_train.index.union(y_val.index)]
unseen = ~text_keys.loc[y_test.index].isin(seen_keys).to_numpy()
print("\n--- Previously Unseen Job Postings Only ---")
print(classification_report(y_test.iloc[unseen], y_test_pred[unseen],
                            target_names=["Real (0)", "Fake (1)"], digits=4))

# ==========================================
# 7. CUSTOM JOB POSTING PREDICTION FUNCTION
# ==========================================
def predict_job_posting(
    title: str,
    description: str,
    company_profile: str = "",
    requirements: str = "",
    benefits: str = "",
    telecommuting: int = 0,
    has_company_logo: int = 0,
    has_questions: int = 0,
    has_salary: int = 0,
    threshold: float = threshold
):
    # The threshold is a log-odds score, not a percentage.
    combined_text = f"{title} {company_profile} {description} {requirements} {benefits}"
    text_features = vectorizer.transform([combined_text])
    meta_features = csr_matrix([[telecommuting, has_company_logo, has_questions, has_salary]])
    combined_features = hstack([text_features, meta_features], format="csr")

    log_prob = model.predict_log_proba(combined_features)[0]
    fake_score = log_prob[1] - log_prob[0]
    verdict = "FLAG FOR REVIEW" if fake_score >= threshold else "NOT FLAGGED"

    print("-" * 55)
    print(f"Job Title        : {title}")
    print(f"Fraud Log Odds   : {fake_score:.2f} (Threshold: {threshold:.2f})")
    print(f"Verdict          : {verdict}")
    print("-" * 55)
    return int(fake_score >= threshold)

# ==========================================
# 8. TEST WITH SAMPLE REAL & FAKE POSTINGS
# ==========================================
print("\nTesting Custom Job Postings:")
predict_job_posting(
    title="Urgent Work From Home Data Entry Clerk - Earn $3500/Week",
    description="Immediate start! No experience required. Earn daily cash payouts from home "
    "processing simple forms. Send bank details for direct wire transfer setup.",
    requirements="Must have internet access and basic typing skills.",
    benefits="Daily cash bonuses, flexible hours.", telecommuting=1, has_salary=1)
predict_job_posting(
    title="Senior Python Backend Engineer",
    description="We are looking for an experienced backend engineer to design scalable REST APIs, "
    "optimize PostgreSQL queries, and maintain CI/CD pipelines.",
    company_profile="Founded in 2016, CloudScale builds enterprise infrastructure monitoring tools.",
    requirements="4+ years of experience with Python, Django or FastAPI, Docker, and AWS.",
    benefits="Health insurance, 401(k) matching, annual learning stipend.",
    has_company_logo=1, has_questions=1, has_salary=1)
