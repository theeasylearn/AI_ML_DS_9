# ============================================================
# DECISION TREE REGRESSION
# House Price Prediction
# ============================================================
# ------------------------------------------------------------
# STEP 1: Install KaggleHub
# ------------------------------------------------------------

# Run this only once in Google Colab / Jupyter
# !pip install kagglehub


# ------------------------------------------------------------
# STEP 2: Import libraries
# ------------------------------------------------------------

# Used to download dataset from Kaggle
import kagglehub

# Used to work with datasets
import pandas as pd

# Used for mathematical calculations
import numpy as np

# Used to split data into training and testing data
from sklearn.model_selection import train_test_split

# Decision Tree Regression algorithm
from sklearn.tree import DecisionTreeRegressor

# Evaluation metrics
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score


# ------------------------------------------------------------
# STEP 3: Download dataset from Kaggle
# ------------------------------------------------------------
path = kagglehub.dataset_download(
    "harlfoxem/housesalesprediction"
)
print(path)
# ------------------------------------------------------------
# STEP 4: Load the dataset
# ------------------------------------------------------------
df = pd.read_csv(path + "/kc_house_data.csv")

df = df.dropna()

print(df.shape)
# ------------------------------------------------------------
# STEP 5: Display the dataset
# ------------------------------------------------------------

print("\nFirst 5 rows:")
print(df.head())

# ------------------------------------------------------------
# STEP 6: Display dataset information
# ------------------------------------------------------------

print("\nColumn Names:")
# print(df.columns)

print("\nDataset Information:")
# df.info()

# ------------------------------------------------------------
# STEP 7: Check missing values
# ------------------------------------------------------------

print("\nMissing Values:")
print(df.isnull().sum())
# ============================================================
# STEP 8: Select input features (Added view, zipcode, & house_age)
# ============================================================

# Create house_age from yr_built (KC dataset is from 2014-2015)
df["house_age"] = 2026 - df["yr_built"]

X = df[[
    "bedrooms",
    "bathrooms",
    "sqft_living",
    "sqft_lot",
    "floors",
    "waterfront",
    "view",          # <-- Added view rating (0 to 4)
    "condition",
    "grade",
    "sqft_above",
    "sqft_basement",
    "yr_built",
    "yr_renovated",
    "sqft_living15",
    "sqft_lot15",
    "lat",
    "long",
    "zipcode",       # <-- Added zipcode for neighborhood pricing
    "house_age"      # <-- Added engineered feature
]]

y = df["price"]

# ------------------------------------------------------------
# STEP 10: Split dataset
# ------------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
)

# ------------------------------------------------------------
# STEP 11: Create & Tune Decision Tree Regressor using GridSearchCV
# ------------------------------------------------------------
# from sklearn.model_selection import GridSearchCV

# # Define the parameter grid to find the best tree configuration
# param_grid = {
#     "criterion": ["squared_error", "absolute_error"],
#     "max_depth": [6,8,10,12, 15, 18, 22, 25, None],
#     "min_samples_split": [2, 5, 10],
#     "min_samples_leaf": [1, 2, 4]
# }

# base_tree = DecisionTreeRegressor(random_state=42)

# # Grid search automatically finds the best combination for R²
# grid_search = GridSearchCV(
#     estimator=base_tree,
#     param_grid=param_grid,
#     cv=5,               # 5-fold cross validation
#     scoring="r2",
#     n_jobs=-1           # Use all CPU cores for fast training
# )

# print("\nTuning hyperparameters... Please wait.")
# grid_search.fit(X_train, y_train)

# # Use the best model found by grid search
# model = grid_search.best_estimator_

model = DecisionTreeRegressor(criterion= 'squared_error',
                              max_depth= 12, 
                              min_samples_leaf= 4,
                              min_samples_split= 10)

# print("\nBest Hyperparameters Found:")
# print(grid_search.best_params_)

model.fit(X_train,y_train)

y_pred = model.predict(X_test)
result = pd.DataFrame({
    "Actual Price": y_test.values,
    "Predicted Price": y_pred
})

# Format both columns with commas and 2 decimal places
result["Actual Price"] = result["Actual Price"].map("{:,.2f}".format)
result["Predicted Price"] = result["Predicted Price"].map("{:,.2f}".format)

print("\nActual vs Predicted Prices:")
print(result.head(50))
mae = mean_absolute_error(y_test,y_pred)
print("\nMean Absolute Error (MAE):")
print(f"₹{mae:,.2f}")
mse = mean_squared_error(y_test,y_pred)

print("\nMean Squared Error (MSE):")
print(f"{mse:,.2f}")
rmse = np.sqrt(mse)
print("\nRoot Mean Squared Error (RMSE):")
print(f"{rmse:,.2f}")
r2 = r2_score(y_test,y_pred)
print("\nR² Score:")
print(f"{r2:.4f}")
print("\nModel training completed!")