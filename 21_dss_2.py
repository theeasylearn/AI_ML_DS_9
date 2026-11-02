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
print(df.columns)

print("\nDataset Information:")
# df.info()

'''
['id', 'date', 'price', 'bedrooms', 'bathrooms', 'sqft_living',
'sqft_lot', 'floors', 'waterfront', 'view', 'condition', 'grade',
'sqft_above', 'sqft_basement', 'yr_built', 'yr_renovated', 'zipcode',
'lat', 'long', 'sqft_living15', 'sqft_lot15']
'''


# ------------------------------------------------------------
# STEP 7: Check missing values
# ------------------------------------------------------------

print("\nMissing Values:")
print(df.isnull().sum())
# exit(1)
# ------------------------------------------------------------
# STEP 8: Select input features
# ------------------------------------------------------------

# We are using the following information
# to predict the house price.

X = df[
    [
        "bedrooms",
        "bathrooms",
        "sqft_living",
        "sqft_lot",
        "floors",
        "waterfront",
        "condition",
        "grade",
        "sqft_above",
        "sqft_basement",
        "yr_built",
        "yr_renovated",
        "sqft_living15",
        "sqft_lot15",
    ]
]


# ------------------------------------------------------------
# STEP 9: Select target/output
# ------------------------------------------------------------

# price is the value we want to predict.

y = df["price"]


# ------------------------------------------------------------
# STEP 10: Split dataset
# ------------------------------------------------------------

# 80% → Training data
# 20% → Testing data

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
)
print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))
# ------------------------------------------------------------
# STEP 11: Create Decision Tree Regressor
# ------------------------------------------------------------

model = DecisionTreeRegressor(
    criterion="squared_error",
    max_depth=5,
    random_state=42
)


# ------------------------------------------------------------
# STEP 12: Train the model
# ------------------------------------------------------------

model.fit(X_train,y_train)

print("\nModel training completed!")


# ------------------------------------------------------------
# STEP 13: Make predictions
# ------------------------------------------------------------
y_pred = model.predict(X_test)


# ------------------------------------------------------------
# STEP 14: Display Actual vs Predicted prices
# ------------------------------------------------------------

result = pd.DataFrame({
    "Actual Price": y_test.values,
    "Predicted Price": y_pred
})


# Format prices with commas
# Example:
# 6250000 → 6,250,000

print("\nActual vs Predicted Prices:")
print(result.head(50).to_string(index=False))
# ------------------------------------------------------------
# STEP 15: Calculate MAE
# ------------------------------------------------------------

mae = mean_absolute_error(y_test,y_pred)

print("\nMean Absolute Error (MAE):")
print(f"₹{mae:,.2f}")


# ------------------------------------------------------------
# STEP 16: Calculate MSE
# ------------------------------------------------------------

mse = mean_squared_error(y_test,y_pred)

print("\nMean Squared Error (MSE):")
print(f"{mse:,.2f}")


# ------------------------------------------------------------
# STEP 17: Calculate RMSE
# ------------------------------------------------------------
rmse = np.sqrt(mse)
print("\nRoot Mean Squared Error (RMSE):")
print(f"{rmse:,.2f}")

# ------------------------------------------------------------
# STEP 18: Calculate R² Score
# ------------------------------------------------------------
r2 = r2_score(y_test,y_pred)

print("\nR² Score:")
print(f"{r2:.4f}")

exit(1)
# ------------------------------------------------------------
# STEP 19: Predict price of a new house
# ------------------------------------------------------------

# New house information:
#
# Area       = 1500 sq.ft
# Bedrooms   = 3
# Bathrooms  = 2
# Stories    = 2
# Parking    = 1

new_house = [[
    1500,
    3,
    2,
    2,
    1
]]


# Make prediction
new_prediction = model.predict(
    new_house
)


# Display prediction
print("\n-----------------------------------")
print("NEW HOUSE PRICE PREDICTION")
print("-----------------------------------")

print(
    f"Predicted House Price: ₹{new_prediction[0]:,.0f}"
)