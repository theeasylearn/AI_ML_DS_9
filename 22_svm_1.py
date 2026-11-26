# SVM Classification: Email Spam Detection
# Dataset: Kaggle Spam Mails Dataset

# 1. Import libraries
import kagglehub
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

from sklearn.metrics import (accuracy_score,classification_report,ConfusionMatrixDisplay)


# 2. Download the Kaggle dataset
print("Downloading dataset...")

path = kagglehub.dataset_download(
    "venky73/spam-mails-dataset"
)
# 3. Find and load the CSV file
df = pd.read_csv(path + "/spam_ham_dataset.csv")
print("\nFirst five rows:")
print(df.head()) #first 5 rows
print("\nDataset shape:", df.shape)
print("\nColumns:", df.columns.tolist())
# exit(1)
# 4. Prepare the dataset
# drop rows in which either text or label in not available
df = df.dropna(subset=["text", "label"]).copy()
print("\nDataset shape after drop :", df.shape)

df["text"] = df["text"].astype(str)
#convert label column content into lower case 
# (1st convert into string, 2nd remove leading trailing space, 3rd convert into lower)
df["label"] = df["label"].astype(str).str.strip().str.lower()

#ensure df has only row where label must either spam or ham
df = df[df["label"].isin(["spam", "ham"])]

X = df["text"]
y = df["label"]

#count how many output label
print("\nEmail categories:")
print(y.value_counts())
# exit(1)


# 5. Split training and testing data
X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.20,random_state=42,stratify=y)

print("\nTraining emails:", len(X_train)) #available mail for training purpose
print("Testing emails:", len(X_test)) #available email for testing purpose


# 6. Create the SVM model
model = Pipeline([
    ("tfidf", TfidfVectorizer(stop_words="english",ngram_range=(1, 2),max_features=20000)),
    ("svm", LinearSVC(random_state=42))
    ])


# 7. Train the model
print("\nTraining SVM model...")

model.fit(X_train, y_train)

print("Training completed!")


# 8. Evaluate the model
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))
# exit(0)


#  10. Test new emails
new_emails = [
    "Congratulations! You won a free iPhone. Claim now!",
    "Please attend the project meeting tomorrow.",
    "URGENT! Claim your cash prize immediately.",
    "Your college examination timetable is published.",
    "Earn money fast from home. Click here now!",
    "Please review the attached project report."
]

predictions = model.predict(new_emails)

print("\nNew Email Predictions:")

for email, prediction in zip(new_emails, predictions):
    print("\nEmail:", email)
    print("Prediction:", prediction.upper())


