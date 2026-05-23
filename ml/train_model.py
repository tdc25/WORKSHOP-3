import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# =========================================
# LOAD DATASET
# =========================================

df = pd.read_csv(
    "data/processed/unified_happiness.csv"
)


# =========================================
# FEATURES AND TARGET
# =========================================

FEATURES = [
    'gdp',
    'family',
    'health',
    'freedom',
    'generosity',
    'corruption'
]

TARGET = 'happiness_score'


X = df[FEATURES]

y = df[TARGET]


# =========================================
# TRAIN / TEST SPLIT
# =========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.3,
    random_state=42
)


# =========================================
# TRAIN MODEL
# =========================================

model = LinearRegression()

model.fit(
    X_train,
    y_train
)


# =========================================
# PREDICTIONS
# =========================================

y_pred = model.predict(
    X_test
)


# =========================================
# EVALUATION
# =========================================

mae = mean_absolute_error(
    y_test,
    y_pred
)

rmse = mean_squared_error(
    y_test,
    y_pred
) ** 0.5

r2 = r2_score(
    y_test,
    y_pred
)


print("\n==============================")
print("MODEL EVALUATION")
print("==============================\n")

print(f"MAE: {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R2 Score: {r2:.4f}")


# =========================================
# SAVE MODEL
# =========================================

os.makedirs(
    "models",
    exist_ok=True
)

joblib.dump(
    model,
    "models/model.pkl"
)

print("\nModel saved successfully")