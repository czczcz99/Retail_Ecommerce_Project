import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# directories
project_root = Path(__file__).resolve().parent.parent
cleaned_dir = project_root / "data" / "cleaned"
visualizations_dir = project_root / "visualizations"

# load census data
census = pd.read_csv(
    cleaned_dir / "census_ecommerce_adjusted.csv"
)

# quarterly data into annual observations
annual_census = census.groupby("year", as_index=False)[
    ["total_retail_sales", "ecommerce_sales"]
].sum()

annual_census["ecommerce_share_pct"] = (
    annual_census["ecommerce_sales"]
    / annual_census["total_retail_sales"] * 100
)

annual_census = annual_census.sort_values("year")

# MODEL 1: NATIONAL E-COMMERCE SHARE

# chronological training/testing split
train = annual_census[
    annual_census["year"] <= 2021
]

test = annual_census[
    annual_census["year"] > 2021
]

# independent variable
X_train = train[["year"]]
X_test = test[["year"]]

# dependent variable
y_train = train["ecommerce_share_pct"]
y_test = test["ecommerce_share_pct"]

# train linear regression model
model = LinearRegression()
model.fit(X_train, y_train)

# generate predictions
predictions = model.predict(X_test)

# evaluate model
mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

print("\n--- NATIONAL E-COMMERCE REGRESSION ---")

print(f"Training observations: {len(train)}")
print(f"Testing observations: {len(test)}")
print(f"Coefficient: {model.coef_[0]:.4f}")
print(f"MAE: {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R-squared: {r2:.4f}")

# compare actual and predicted values
results = pd.DataFrame({
    "year": test["year"],
    "actual_share": y_test,
    "predicted_share": predictions
})

print("\n--- ACTUAL VS PREDICTED ---")
print(results.round(3).to_string(index=False))

# BASELINE MODEL

# predict with previous year's actual share
baseline_predictions = (
    annual_census["ecommerce_share_pct"]
    .shift(1)
    .loc[test.index]
)

baseline_mae = mean_absolute_error(
    y_test, baseline_predictions
)

baseline_rmse = np.sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

print("\n--- BASELINE MODEL ---")
print(f"Baseline MAE: {baseline_mae:.4f}")
print(f"Baseline RMSE: {baseline_rmse:.4f}")

# REGRESSION MODEL VISUALIZATION

sns.set_theme(style="whitegrid")

plt.figure(figsize=(12, 6))

# plot historical training observations
plt.plot(
    train["year"],
    y_train,
    marker="o",
    label="Training Data"
)

# plot actual testing observations
plt.plot(
    test["year"],
    y_test,
    marker="o",
    label="Actual Test Data"
)

# plot regression predictions
plt.plot(
    test["year"],
    predictions,
    marker="s",
    linestyle="--",
    label="Predicted Test Data"
)

# mark the training/testing boundary
plt.axvline(
    x=2021.5,
    color="gray",
    linestyle="--",
    label="Train/Test Split"
)

plt.title("National E-Commerce Share: Regression Evaluation")
plt.xlabel("Year")
plt.ylabel("E-Commerce Share (%)")
plt.xticks(range(2010, 2026), rotation=45)
plt.legend()
plt.tight_layout()

plt.savefig(
    visualizations_dir / "regression_evaluation.png",
    dpi=300
)

# plt.show()
plt.close()

# export model evaluation results
results.to_csv(
    cleaned_dir / "regression_test_results.csv",
    index=False
)

# FUTURE E-COMMERCE 

# Train  new model with historical data
forecast_model = LinearRegression()

forecast_model.fit(
    annual_census[["year"]],
    annual_census["ecommerce_share_pct"]
)

# future years
future_years = pd.DataFrame({
    "year": range(2026, 2031)
})

# future predictions
future_years["predicted_ecommerce_share"] = (
    forecast_model.predict(future_years[["year"]])
)

print("\n--- FUTURE E-COMMERCE FORECAST ---")

print(
    future_years.round(3).to_string(index=False)
)

# export
future_years.to_csv(
    cleaned_dir / "ecommerce_forecast.csv",
    index=False
)

# FORECAST VISUALIZATION

plt.figure(figsize=(12, 6))

plt.plot(
    annual_census["year"],
    annual_census["ecommerce_share_pct"],
    marker="o",
    label="Historical Data"
)

plt.plot(
    future_years["year"],
    future_years["predicted_ecommerce_share"],
    marker="s",
    linestyle="--",
    color="red",
    label="Projected E-Commerce Share"
)

plt.axvline(
    x=2025.5,
    color="gray",
    linestyle="--",
    label="Forecast Boundary"
)

plt.title("U.S. E-Commerce Share Forecast (2010–2030)")
plt.xlabel("Year")
plt.ylabel("E-Commerce Share (%)")
plt.xticks(range(2010, 2031), rotation=45)
plt.legend()
plt.tight_layout()

plt.savefig(
    visualizations_dir / "ecommerce_forecast.png",
    dpi=300
)

# plt.show()
plt.close()

print("\nRegression and forecasting completed.")