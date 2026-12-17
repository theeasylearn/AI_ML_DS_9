
import re
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# ==================================================
# STEP 1: CREATE DATASET
# ==================================================

data = [
    # Food
    ("Rs 245 debited to zomato@hdfcbank for food order", "Food"),
    ("INR 180 paid to swiggy@icici for food delivery", "Food"),
    ("UPI payment of Rs 540 to dominos for pizza order", "Food"),
    ("Rs 120 paid to burgerking for burger and fries", "Food"),
    ("Rs 95 spent at tea post cafe for snacks", "Food"),
    ("Rs 310 debited to mcdonalds for dinner", "Food"),
    ("Paid Rs 450 at garden restaurant for lunch", "Food"),
    ("INR 220 sent to subway for sandwich order", "Food"),
    ("Rs 600 paid at local restaurant for family dinner", "Food"),
    ("Rs 80 paid at bakery for cake and snacks", "Food"),
    ("Paid Rs 150 at coffee cafe for breakfast", "Food"),
    ("Rs 350 spent on pizza and food delivery", "Food"),
    ("UPI debit Rs 280 at hotel restaurant for lunch", "Food"),
    ("Rs 100 paid to food stall for breakfast", "Food"),
    ("INR 200 paid to cafe for coffee and sandwich", "Food"),
    ("Rs 550 debited for online meal and dinner order", "Food"),

    # Travel
    ("Rs 1450 paid to irctc@sbi for railway ticket booking", "Travel"),
    ("INR 210 paid to uber@axisbank for cab ride", "Travel"),
    ("Rs 85 debited to olacabs for auto ride", "Travel"),
    ("Paid Rs 650 to redbus for bus ticket booking", "Travel"),
    ("Rs 500 debited at hpcl petrol pump for fuel", "Travel"),
    ("INR 1200 paid to makemytrip for flight booking", "Travel"),
    ("Rs 350 paid for airport taxi ride", "Travel"),
    ("Rs 60 spent on metro train ticket", "Travel"),
    ("INR 900 paid at petrol pump for diesel fuel", "Travel"),
    ("Rs 250 sent to rapido for bike ride", "Travel"),
    ("Rs 150 debited for highway toll payment", "Travel"),
    ("Paid Rs 800 for intercity bus travel ticket", "Travel"),
    ("Rs 180 spent for railway train ticket", "Travel"),
    ("UPI payment Rs 400 to taxi service for cab travel", "Travel"),
    ("Rs 100 paid for highway toll and parking", "Travel"),
    ("Rs 500 paid for airport flight ticket", "Travel"),

    # Utilities
    ("Rs 299 debited to jio@paytm for mobile recharge", "Utilities"),
    ("INR 1850 paid to torrent power for electricity bill", "Utilities"),
    ("Rs 799 debited to airtel for broadband bill", "Utilities"),
    ("Paid Rs 950 to indane for gas cylinder bill", "Utilities"),
    ("Rs 499 paid to tataplay for dth recharge", "Utilities"),
    ("INR 650 paid to vodafone for postpaid mobile bill", "Utilities"),
    ("Rs 1300 paid to pgvcl for electricity bill", "Utilities"),
    ("Rs 450 debited for municipal water bill", "Utilities"),
    ("Paid Rs 999 for home internet broadband recharge", "Utilities"),
    ("Rs 850 paid for cooking gas cylinder", "Utilities"),
    ("UPI payment Rs 199 for prepaid mobile recharge", "Utilities"),
    ("Rs 2100 debited for monthly electricity charges", "Utilities"),
    ("Rs 350 paid for television dth recharge", "Utilities"),
    ("INR 750 sent for wifi internet bill", "Utilities"),
    ("Rs 300 paid for water utility charges", "Utilities"),
    ("Rs 420 debited for monthly postpaid phone bill", "Utilities"),

    # Shopping
    ("Rs 1299 debited to amazon@apl for online shopping", "Shopping"),
    ("INR 899 paid to flipkart for electronics shopping", "Shopping"),
    ("Rs 1599 debited to myntra for fashion clothes", "Shopping"),
    ("Paid Rs 2450 to dmart for grocery shopping", "Shopping"),
    ("Rs 450 debited to meesho for apparel order", "Shopping"),
    ("INR 3200 paid to nykaa for beauty products", "Shopping"),
    ("Rs 800 paid at clothing store for jeans", "Shopping"),
    ("Rs 600 spent at supermarket for grocery items", "Shopping"),
    ("Paid Rs 2200 at footwear store for shoes", "Shopping"),
    ("Rs 1500 debited for mobile accessories shopping", "Shopping"),
    ("Rs 700 paid for online cosmetics products", "Shopping"),
    ("INR 3500 sent to electronics store for headphones", "Shopping"),
    ("Rs 1200 paid for clothing and fashion accessories", "Shopping"),
    ("Rs 350 debited at grocery store for household items", "Shopping"),
    ("Rs 950 spent on shoes and apparel shopping", "Shopping"),
    ("UPI payment Rs 400 for beauty cosmetics products", "Shopping")
]

df = pd.DataFrame(data, columns=["sms_text", "category"])

print("Total Records:", len(df))
print(df.head())
print(df["category"].value_counts())

# ==================================================
# STEP 2: TEXT PREPROCESSING
# ==================================================

def clean_sms(sms):
    # Rs 245 debited to zomato@hdfcbank for food order
    # print("before cleaning",sms)

    # Convert text into lowercase
    sms = sms.lower()

    # Remove bank suffix from UPI address
    sms = re.sub(r"@[\w.-]+", " ", sms)

    # Remove masked account numbers such as XX1234
    sms = re.sub(r"\bxx+\d+\b", " ", sms)

    # Remove amounts and numerical reference numbers
    sms = re.sub(r"\d+(?:[,.]\d+)*", " ", sms)

    # print("after cleaning",sms)
    
    return sms

# Common words that do not help identify the category
common_words = [
    "rs", "inr", "upi", "paid", "debited", "debit",
    "payment", "sent", "spent", "from", "to", "for",
    "via", "and", "at", "on", "of", "the", "in",
    "ac", "ref", "txn", "account", "bank"
]

# ==================================================
# STEP 3: SEPARATE INPUT AND OUTPUT
# ==================================================

X = df["sms_text"]
y = df["category"]

# ==================================================
# STEP 4: SPLIT DATASET
# ==================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

# ==================================================
# STEP 5: CONVERT TEXT INTO NUMERICAL DATA
# ==================================================

vectorizer = CountVectorizer(preprocessor=clean_sms,stop_words=common_words)

X_train_counts = vectorizer.fit_transform(X_train)
X_test_counts = vectorizer.transform(X_test)

print("\nTotal Features:", len(vectorizer.get_feature_names_out()))
# Display sample word count matrix
word_count_df = pd.DataFrame(
    X_train_counts[:5].toarray(),
    columns=vectorizer.get_feature_names_out()
)

print("\nSample Word Count Matrix:")
print(word_count_df)
# exit(1)

# ==================================================
# STEP 6: TRAIN MULTINOMIAL NAIVE BAYES MODEL
# ==================================================

model = MultinomialNB(alpha=1.0)

model.fit(X_train_counts, y_train)

# ==================================================
# STEP 7: TEST MODEL
# ==================================================

y_pred = model.predict(X_test_counts)

accuracy = accuracy_score(y_test, y_pred)

print("\nAccuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# ==================================================
# STEP 8: CONFUSION MATRIX
# ==================================================

matrix = confusion_matrix(
    y_test,
    y_pred,
    labels=model.classes_
)

confusion_df = pd.DataFrame(
    matrix,
    index=model.classes_,
    columns=model.classes_
)

print("\nConfusion Matrix:")
print(confusion_df)

# ==================================================
# STEP 9: CLASSIFY NEW SMS MESSAGES
# ==================================================

new_sms = [
    "Rs 320 debited from A/c XX4510 to swiggy@axisbank for late night dinner",
    "INR 1120 paid to pgvcl electricity bill payment via UPI",
    "Paid Rs 430 to uber@hdfcbank for airport cab ride",
    "Rs 1999 debited to flipkart@icici for shoes shopping",
    "Rs 260 paid to honest_restaurant@sbi for family food order",
    "Rs 500 paid to rahul@upi"
]

# Convert new messages using existing vocabulary
new_sms_counts = vectorizer.transform(new_sms)

predictions = model.predict(new_sms_counts)
probabilities = model.predict_proba(new_sms_counts)

print("\nNew SMS Classification:")

for sms, word_counts, category, probability in zip(
    new_sms, new_sms_counts, predictions, probabilities
):

    print("\nSMS:", sms)

    # Check whether any known word is available
    if word_counts.nnz == 0:
        print("Category: Unknown")
    else:
        print("Category:", category)
        print("Model Probability:",
              round(max(probability) * 100, 2), "%")
