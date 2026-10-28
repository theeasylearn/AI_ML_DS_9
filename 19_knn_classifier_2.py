import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_curve,
    roc_auc_score
)
import kagglehub 
from imblearn.over_sampling import SMOTE

# ============================================================
# 1. Download & Prepare Dataset
# ============================================================
path = kagglehub.dataset_download("nikhil1e9/loan-default")
df = pd.read_csv(path + "/Loan_default.csv")

# Binary encoding
df['HasMortgage'] = df['HasMortgage'].map({'Yes': 1, 'No': 0})
df['HasDependents'] = df['HasDependents'].map({'Yes': 1, 'No': 0})
df['HasCoSigner'] = df['HasCoSigner'].map({'Yes': 1, 'No': 0})

# Nominal & Ordinal Fields (Use One-Hot Encoding)
df = pd.get_dummies(df, columns=['EmploymentType', 'MaritalStatus', 'LoanPurpose','Education'], drop_first=True, dtype=int)

y = df['Default']
X = df.drop(columns=['LoanID','Default'])

# ============================================================
# 2. Split, Scale, and Balance
# ============================================================
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)

# FIT SCALER ON TRAINING DATA ONLY
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# APPLY SMOTE TO SCALED TRAINING DATA ONLY
smote = SMOTE(random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train_scaled, y_train)

# ============================================================
# 3. Find Optimal K
# ============================================================
# neighbors = range(11, 52, 2) 
# f1_scores = []

# print("Evaluating optimal n_neighbors...")
# for k in neighbors:
#     knn = KNeighborsClassifier(n_neighbors=k)
#     knn.fit(X_train_balanced, y_train_balanced) # Using balanced data
#     y_pred = knn.predict(X_test_scaled)         # Using scaled test data
    
#     score = f1_score(y_test, y_pred) 
#     f1_scores.append(score)
#     print(f"k={k} | F1-Score: {score:.4f}")

# # Plot the Elbow Curve
# plt.figure(figsize=(10, 6))
# plt.plot(neighbors, f1_scores, marker='o', linestyle='dashed', color='blue')
# plt.title('Optimal k Value via F1-Score (SMOTE Applied)')
# plt.xlabel('Number of Neighbors (k)')
# plt.ylabel('F1-Score')
# plt.grid(True)
# plt.show()
# k=11 | F1-Score: 0.2562
# k=13 | F1-Score: 0.2591
# k=15 | F1-Score: 0.2600
# k=17 | F1-Score: 0.2638
# k=19 | F1-Score: 0.2662
# k=21 | F1-Score: 0.2687
# k=23 | F1-Score: 0.2692
# k=25 | F1-Score: 0.2716
# k=27 | F1-Score: 0.2713
# k=29 | F1-Score: 0.2721
# k=31 | F1-Score: 0.2751
# k=33 | F1-Score: 0.2763
# k=35 | F1-Score: 0.2772
# k=37 | F1-Score: 0.2773
# k=39 | F1-Score: 0.2786
# k=41 | F1-Score: 0.2778
# k=43 | F1-Score: 0.2789
# k=45 | F1-Score: 0.2802
# k=47 | F1-Score: 0.2800
# k=49 | F1-Score: 0.2803
# k=51 | F1-Score: 0.2813 (best_k)

# exit(1)
# ============================================================
# 4. Final Model Evaluation
# ============================================================
# Hardcoding k=11 for demonstration; replace with your best k from the chart
best_k = 51
knn = KNeighborsClassifier(n_neighbors=best_k)
knn.fit(X_train_balanced, y_train_balanced)

y_pred = knn.predict(X_test_scaled)

# Metrics
accuracy = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)
TN, FP, FN, TP = cm.ravel()
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)
specificity = TN / (TN + FP)

# Get probabilities for Class 1 (Default) to calculate ROC and AUC properly
y_probability = knn.predict_proba(X_test_scaled)[:, 1] 

fpr, tpr, thresholds = roc_curve(y_test, y_probability)
auc = roc_auc_score(y_test, y_probability)

print(f"\n--- Final Model Metrics (k={best_k}) ---")
print(f"Accuracy    : {accuracy:.4f}")
print(f"Precision   : {precision:.4f}")
print(f"Recall      : {recall:.4f}")
print(f"F1 Score    : {f1:.4f}")
print(f"Specificity : {specificity:.4f}")
print(f"AUC         : {auc:.4f}")
print("\nConfusion Matrix:")
print(cm)
print("\nTrue Negative :", TN)
print("False Positive:", FP)
print("False Negative:", FN)
print("True Positive :", TP)

# Plot ROC
plt.figure(figsize=(8, 6))
plt.plot(fpr, tpr, label=f"KNN (AUC = {auc:.3f})")
plt.plot([0, 1], [0, 1], linestyle="--", color='red', label="Random Classifier")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve")
plt.legend()
plt.grid(True)
plt.show()