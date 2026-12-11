import os
import kagglehub
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from scipy.stats import norm
from sklearn.model_selection import train_test_split, GridSearchCV, StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
# =====================================================================
# 1. DOWNLOAD AND LOAD DATASET
# =====================================================================
path = kagglehub.dataset_download("aljarah/xapi-edu-data")
print(path) 
# exit(1)

df = pd.read_csv(os.path.join(path, "xAPI-Edu-Data.csv"))
print("Dataset Shape:", df.shape)
print("\nMissing Values:")
print(df.isnull().sum())
# =====================================================================
# 2. PREPARE TARGET VARIABLE
# =====================================================================
# Convert academic performance categories into risk categories
status_mapping = {
    "L": "At Risk",
    "M": "Moderate",
    "H": "On Track"
}
df["Risk_Alert"] = df["Class"].map(status_mapping)
# Remove records with invalid or missing target values
df = df.dropna(subset=["Risk_Alert"])
print("\nTarget Class Distribution:")
print(df["Risk_Alert"].value_counts())
# =====================================================================
# 3. DEFINE INPUT FEATURES
# =====================================================================
# Original behavioral features
activity_features = [
    "raisedhands",
    "VisITedResources",
    "AnnouncementsView",
    "Discussion"
]
# Student attendance
attendance_features = [
    "StudentAbsenceDays"
]
# Parental involvement and satisfaction
parent_features = [
    "ParentAnsweringSurvey",
    "ParentschoolSatisfaction"
]
# Academic background
academic_features = [
    "GradeID",
    "Topic",
    "Semester"
]

all_features = activity_features + attendance_features + parent_features + academic_features

# =====================================================================
# 4. FEATURE ENGINEERING
# =====================================================================
def create_features(data):
    # Create a copy to avoid modifying original data
    data = data.copy()
    # Calculate overall student engagement score
    data["EngagementScore"] = data[activity_features].mean(axis=1)
    # Square root transformation may reduce skewness
    for feature in activity_features:
        data["sqrt_" + feature] = np.sqrt(data[feature].clip(lower=0))
    return data
X = create_features(df[all_features])
print(X.head())

y = df["Risk_Alert"]

transformed_features = ["sqrt_" + feature for feature in activity_features]
# =====================================================================
# 5. SPLIT DATASET
# =====================================================================
# Keep the original split for fair performance comparison
# 75% training and 25% testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)
print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

exit(1)

# =====================================================================
# 6. TRAIN ORIGINAL MODEL FOR COMPARISON
# =====================================================================
original_model = GaussianNB()
original_model.fit(X_train[activity_features], y_train)
# =====================================================================
# 7. DEFINE DIFFERENT FEATURE COMBINATIONS
# =====================================================================
# Each combination contains numerical and categorical features
# Cross-validation determines which combination performs best
feature_combinations = {
    "Activity Only": (
        activity_features,
        []
    ),
    "Activity + Attendance": (
        activity_features,
        attendance_features
    ),
    "Activity + Parents": (
        activity_features,
        parent_features
    ),
    "Activity + Attendance + Parents": (
        activity_features,
        attendance_features + parent_features
    ),
    "Activity + Attendance + Parents + Academic": (
        activity_features,
        attendance_features + parent_features + academic_features
    ),
    "Transformed Activity + Attendance": (
        transformed_features,
        attendance_features
    ),
    "Transformed Activity + Attendance + Parents": (
        transformed_features,
        attendance_features + parent_features
    ),
    "Transformed Activity + All Features": (
        transformed_features,
        attendance_features + parent_features + academic_features
    ),
    "Engagement Score + Attendance + Parents": (
        ["EngagementScore"],
        attendance_features + parent_features
    ),
    "Engagement Score + All Features": (
        ["EngagementScore"],
        attendance_features + parent_features + academic_features
    )
}
# =====================================================================
# 8. CREATE DATA PREPROCESSING FUNCTION
# =====================================================================
def create_preprocessor(numerical_features, categorical_features):
    # Replace missing numerical values with median
    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])
    # Replace missing categorical values with most frequent value
    # Convert categorical values into numerical values
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore",
            drop="if_binary",
            sparse_output=False
        ))
    ])
    # Apply suitable preprocessing to each feature type
    preprocessor = ColumnTransformer(
        transformers=[
            ("numerical", numerical_pipeline, numerical_features),
            ("categorical", categorical_pipeline, categorical_features)
        ],
        remainder="drop",
        verbose_feature_names_out=False
    )
    return preprocessor
# =====================================================================
# 9. HYPERPARAMETER TUNING SETTINGS
# =====================================================================
# Default GaussianNB var_smoothing is 1e-9
# Test different values to improve numerical stability
smoothing_values = np.logspace(-10, 0, 21)
# Calculate equal class prior probabilities
number_of_classes = y_train.nunique() #nunique return no of unique values 3
equal_priors = np.full(number_of_classes, 1 / number_of_classes)
parameter_grid = {
    # Try model with and without feature scaling
    "scaler": ["passthrough", StandardScaler()],
    # Try different variance smoothing values
    "gnb__var_smoothing": smoothing_values,
    # None means probabilities learned from training data
    "gnb__priors": [None, equal_priors]
}

# Maintain class distribution in every fold
cross_validation = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)
# Evaluate both accuracy and macro F1 score
scoring_metrics = {
    "accuracy": "accuracy",
    "macro_f1": "f1_macro"
}
# =====================================================================
# 10. FIND BEST FEATURE COMBINATION AND MODEL PARAMETERS
# =====================================================================
best_model = None
best_cv_accuracy = -1
best_feature_combination = None
best_parameters = None
model_results = []
print("\nSearching for the Best GaussianNB Model")
print("=" * 65)
for combination_name, features in feature_combinations.items():
    numerical_features, categorical_features = features
    # Create preprocessing steps for current feature combination
    preprocessor = create_preprocessor(
        numerical_features, categorical_features
    )
    # Create machine learning pipeline
    model_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("scaler", "passthrough"),
        ("gnb", GaussianNB())
    ])
    # Search for best hyperparameters
    grid_search = GridSearchCV(
        estimator=model_pipeline,
        param_grid=parameter_grid,
        scoring=scoring_metrics,
        refit="accuracy",
        cv=cross_validation,
        n_jobs=-1
    )
    # Use only training data for model selection
    grid_search.fit(X_train, y_train)
    cv_accuracy = grid_search.best_score_
    cv_f1 = grid_search.cv_results_["mean_test_macro_f1"][grid_search.best_index_]
    print(f"{combination_name}: Accuracy = {cv_accuracy * 100:.2f}%")
    # Store performance of current feature combination
    model_results.append({
        "Feature Combination": combination_name,
        "CV Accuracy (%)": cv_accuracy * 100,
        "CV Macro F1": cv_f1,
        "Var Smoothing": grid_search.best_params_["gnb__var_smoothing"]
    })
    # Update best model if current model performs better
    if cv_accuracy > best_cv_accuracy:
        best_cv_accuracy = cv_accuracy
        best_model = grid_search.best_estimator_
        best_feature_combination = combination_name
        best_parameters = grid_search.best_params_
# =====================================================================
# 11. DISPLAY FEATURE COMBINATION PERFORMANCE
# =====================================================================
results_df = pd.DataFrame(model_results)
results_df = results_df.sort_values(
    by="CV Accuracy (%)", ascending=False
)
print("\nFeature Combination Comparison")
print("=" * 65)
print(results_df.round(4).to_string(index=False))
print("\nBest Feature Combination:")
print(best_feature_combination)
print("\nBest Model Parameters:")
print(best_parameters)
print(f"\nBest Cross-Validation Accuracy: {best_cv_accuracy * 100:.2f}%")
# =====================================================================
# 12. EVALUATE ORIGINAL AND OPTIMIZED MODELS
# =====================================================================
# Generate predictions using both models
original_predictions = original_model.predict(X_test[activity_features])
y_pred = best_model.predict(X_test)
# Calculate accuracy
original_accuracy = accuracy_score(y_test, original_predictions)
optimized_accuracy = accuracy_score(y_test, y_pred)
# Calculate Macro F1 score
original_f1 = f1_score(y_test, original_predictions, average="macro")
optimized_f1 = f1_score(y_test, y_pred, average="macro")
print("\nFinal Model Performance")
print("=" * 65)
print(f"Original Model Accuracy  : {original_accuracy * 100:.2f}%")
print(f"Optimized Model Accuracy : {optimized_accuracy * 100:.2f}%")
print(f"Accuracy Improvement     : {(optimized_accuracy - original_accuracy) * 100:+.2f} percentage points")
print(f"\nOriginal Macro F1 Score  : {original_f1:.4f}")
print(f"Optimized Macro F1 Score : {optimized_f1:.4f}")
print("\nOriginal Classification Report:")
print(classification_report(y_test, original_predictions, zero_division=0))
print("\nOptimized Classification Report:")
print(classification_report(y_test, y_pred, zero_division=0))
# =====================================================================
# 13. INSPECT LEARNED GAUSSIAN PARAMETERS
# =====================================================================
# Extract trained GaussianNB model from pipeline
gnb = best_model.named_steps["gnb"]
classes = gnb.classes_
# Get feature names after preprocessing
selected_features = best_model.named_steps["preprocessor"].get_feature_names_out()
# Mean of every feature for each class
means_df = pd.DataFrame(
    gnb.theta_,
    index=classes,
    columns=selected_features
)
# Variance of every feature for each class
variance_df = pd.DataFrame(
    gnb.var_,
    index=classes,
    columns=selected_features
)
print("\nSelected Features:")
print(list(selected_features))
print("\nLearned Means:")
print(means_df.round(4))
print("\nLearned Variances:")
print(variance_df.round(4))
print("\nClass Prior Probabilities:")
for class_name, probability in zip(classes, gnb.class_prior_):
    print(f"{class_name}: {probability * 100:.2f}%")
# =====================================================================
# 14. VISUALIZATION - MODEL PERFORMANCE COMPARISON
# =====================================================================
plt.figure(figsize=(11, 6))
sns.barplot(
    data=results_df,
    x="CV Accuracy (%)",
    y="Feature Combination",
    color="steelblue"
)
plt.title("GaussianNB - Feature Combination Comparison")
plt.xlabel("Cross-Validation Accuracy (%)")
plt.ylabel("Feature Combination")
plt.xlim(0, 100)
plt.tight_layout()
plt.show()
# =====================================================================
# 15. VISUALIZATION - CONFUSION MATRIX
# =====================================================================
class_labels = ["At Risk", "Moderate", "On Track"]
cm = confusion_matrix(y_test, y_pred, labels=class_labels)
plt.figure(figsize=(7, 5))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Purples",
    xticklabels=class_labels,
    yticklabels=class_labels
)
plt.title("Optimized GaussianNB - Confusion Matrix")
plt.xlabel("Predicted Risk Category")
plt.ylabel("Actual Risk Category")
plt.tight_layout()
plt.show()
# =====================================================================
# 16. VISUALIZATION - GAUSSIAN BELL CURVES
# =====================================================================
# Select an engagement feature available in best model
if "VisITedResources" in selected_features:
    feature_to_plot = "VisITedResources"
elif "sqrt_VisITedResources" in selected_features:
    feature_to_plot = "sqrt_VisITedResources"
else:
    feature_to_plot = "EngagementScore"
feature_index = list(selected_features).index(feature_to_plot)
# Apply preprocessing and scaling, excluding classifier
transformed_training_data = best_model[:-1].transform(X_train)
feature_values = transformed_training_data[:, feature_index]
x_values = np.linspace(feature_values.min(), feature_values.max(), 500)
colors = {
    "At Risk": "#d9534f",
    "Moderate": "#f0ad4e",
    "On Track": "#5cb85c"
}
plt.figure(figsize=(10, 5))
for class_index, class_name in enumerate(classes):
    # Retrieve learned mean and standard deviation
    mean = gnb.theta_[class_index, feature_index]
    standard_deviation = np.sqrt(gnb.var_[class_index, feature_index])
    # Calculate Gaussian probability density
    probability_density = norm.pdf(
        x_values,
        loc=mean,
        scale=standard_deviation
    )
    plt.plot(
        x_values,
        probability_density,
        label=class_name,
        color=colors[class_name],
        linewidth=2.2
    )
    plt.fill_between(
        x_values,
        probability_density,
        color=colors[class_name],
        alpha=0.15
    )
plt.title(f"Gaussian Distribution - {feature_to_plot}")
plt.xlabel("Feature Value in Model Input Units")
plt.ylabel("Probability Density")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()
# =====================================================================
# 17. PREDICT RISK FOR NEW STUDENTS
# =====================================================================
sample_students = pd.DataFrame([
    {
        "Student": "Student A - Low Activity",
        "raisedhands": 10,
        "VisITedResources": 12,
        "AnnouncementsView": 5,
        "Discussion": 8,
        "StudentAbsenceDays": "Above-7",
        "ParentAnsweringSurvey": "No",
        "ParentschoolSatisfaction": "Bad",
        "GradeID": "G-08",
        "Topic": "Math",
        "Semester": "F"
    },
    {
        "Student": "Student B - Moderate Activity",
        "raisedhands": 40,
        "VisITedResources": 45,
        "AnnouncementsView": 35,
        "Discussion": 40,
        "StudentAbsenceDays": "Under-7",
        "ParentAnsweringSurvey": "Yes",
        "ParentschoolSatisfaction": "Good",
        "GradeID": "G-08",
        "Topic": "Math",
        "Semester": "F"
    },
    {
        "Student": "Student C - High Activity",
        "raisedhands": 75,
        "VisITedResources": 82,
        "AnnouncementsView": 60,
        "Discussion": 70,
        "StudentAbsenceDays": "Under-7",
        "ParentAnsweringSurvey": "Yes",
        "ParentschoolSatisfaction": "Good",
        "GradeID": "G-08",
        "Topic": "Math",
        "Semester": "F"
    }
])
# Apply same feature engineering used during training
student_features = create_features(sample_students[all_features])
# Predict student risk categories
predictions = best_model.predict(student_features)
# Calculate estimated class probabilities
probabilities = best_model.predict_proba(student_features)
print("\nStudent Risk Alert System")
print("=" * 65)
for index, student in sample_students.iterrows():
    print("\nStudent:", student["Student"])
    print("Predicted Category:", predictions[index])
    print("Predicted Class Probabilities:")
    for class_name, probability in zip(classes, probabilities[index]):
        print(f"  {class_name:10s}: {probability * 100:.2f}%")
# =====================================================================
# 18. SAVE TRAINED MODEL
# =====================================================================
joblib.dump(best_model, "student_risk_gaussian_nb.pkl")
print("\nModel saved successfully.")