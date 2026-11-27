# ============================================================
# SVM REGRESSION: INDIAN STOCK PRICE PREDICTION
# Stock: Reliance Industries (NSE)
# Algorithm: Support Vector Regression (SVR)
# ============================================================

# STEP 1: Import libraries

import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

from sklearn.metrics import (mean_absolute_error,mean_squared_error,r2_score)
import numpy as np

# STEP 2: Download Indian stock market data
ticker = "RELIANCE.NS"
print("Downloading stock data...")
df = yf.Ticker(ticker).history(period="5y",interval="1d",auto_adjust=True)
if df.empty:
    raise RuntimeError(
        "No stock data downloaded. Check your internet connection "
        "and the ticker symbol."
    )

df = df[["Close", "Volume"]].dropna()
print("\nFirst five rows:")
print("\nTotal records:", len(df))

# Feature Engineering
# STEP 3: Create features using previous 5 trading days
# Use the previous five closing prices and volumes
for lag in range(1, 6):
    df[f"Close_lag_{lag}"] = df["Close"].shift(lag)
    df[f"Volume_lag_{lag}"] = df["Volume"].shift(lag)
# Target: today's closing price
df["Target"] = df["Close"]

df = df.dropna()
# print(df.head(10))
# print(df.columns.to_list())
# exit(1)

feature_columns = [
    f"Close_lag_{lag}" for lag in range(1, 6)
] + [
    f"Volume_lag_{lag}" for lag in range(1, 6)
]
print(feature_columns)
X = df[feature_columns]
y = df["Target"]


# STEP 4: Split data chronologically
# Do not shuffle stock market time-series data

split_index = int(len(df) * 0.80)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))


# STEP 5: Create and train the SVR model

# Scaling is important for SVR because its results
# depend on distances and feature magnitudes.

model = make_pipeline(
    StandardScaler(),
    SVR(kernel="rbf", C=100, epsilon=0.1)
)

print("\nTraining SVR model...")

model.fit(X_train, y_train)

print("Model trained successfully!")


# STEP 6: Predict test-set closing prices

y_pred = model.predict(X_test)


# STEP 7: Evaluate model performance

mae = mean_absolute_error(y_test, y_pred)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))

r2 = r2_score(y_test, y_pred)

print("\n========== MODEL PERFORMANCE ==========")

print(f"MAE  : {mae:.2f}")
print(f"RMSE : {rmse:.2f}")
print(f"R²   : {r2:.4f}")


# STEP 8: Compare actual and predicted prices

results = pd.DataFrame({
    "Actual Price": y_test,
    "Predicted Price": y_pred
}, index=y_test.index)

print("\nLast 10 predictions:")
print(results.tail(10).round(2))


# STEP 9: Plot actual vs predicted prices

plt.figure(figsize=(12, 6))

plt.plot(
    results.index,
    results["Actual Price"],
    label="Actual Closing Price"
)

plt.plot(
    results.index,
    results["Predicted Price"],
    label="Predicted Closing Price"
)

plt.title("Reliance Industries: Actual vs SVR Predicted Prices")
plt.xlabel("Date")
plt.ylabel("Price (INR)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


# STEP 10: Predict the next trading day's closing price

# The latest five observed trading days provide the features.
latest_features = pd.DataFrame(
    [[
        df["Close"].iloc[-1],
        df["Close"].iloc[-2],
        df["Close"].iloc[-3],
        df["Close"].iloc[-4],
        df["Close"].iloc[-5],
        df["Volume"].iloc[-1],
        df["Volume"].iloc[-2],
        df["Volume"].iloc[-3],
        df["Volume"].iloc[-4],
        df["Volume"].iloc[-5]
    ]],
    columns=feature_columns
)

next_price = model.predict(latest_features)[0]

print("\n========== NEXT-DAY FORECAST ==========")

print("Latest available closing price:",
      round(df["Close"].iloc[-1], 2))

print("Predicted next trading-day close:",
      round(next_price, 2))
