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

# load combined dataset
combined = pd.read_csv(
    cleaned_dir / "combined_analysis.csv"
)

# load census dataset independently
census = pd.read_csv(
    cleaned_dir / "census_ecommerce_adjusted.csv"
)

# PREPARE NATIONAL E-COMMERCE GROWTH

# aggregate national sales by calendar year
national_growth = (
    census.groupby("year", as_index=False)["ecommerce_sales"]
    .sum()
    .sort_values("year")
)

national_growth = national_growth.rename(
    columns={
        "year": "calendar_year",
        "ecommerce_sales": "national_ecommerce_sales"
    }
)

national_growth["national_ecommerce_growth_pct"] = (
    national_growth["national_ecommerce_sales"]
    .pct_change(fill_method=None) * 100
)

# merge national growth using calendar year
regression_data = combined.merge(
    national_growth[
        ["calendar_year", "national_ecommerce_growth_pct"]
    ],
    on="calendar_year",
    how="left",
    validate="many_to_one"
)

# remove observations without growth rates
regression_data = regression_data.dropna(
    subset=[
        "national_ecommerce_growth_pct",
        "revenue_growth_pct"
    ]
)

sns.set_theme(style="whitegrid")

model_results = []
prediction_results = []

# RETAILER REGRESSION MODELS

for company in sorted(regression_data["company"].unique()):

    company_data = regression_data[
        regression_data["company"] == company
    ].sort_values("calendar_year")

    train = company_data[
        company_data["calendar_year"] <= 2021
    ]

    test = company_data[
        company_data["calendar_year"] > 2021
    ]

    X_train = train[["national_ecommerce_growth_pct"]]
    X_test = test[["national_ecommerce_growth_pct"]]

    y_train = train["revenue_growth_pct"]
    y_test = test["revenue_growth_pct"]

    # train model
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

    # baseline: average historical training growth
    baseline_predictions = np.full(
        len(test),
        y_train.mean()
    )

    baseline_mae = mean_absolute_error(
        y_test, baseline_predictions
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(y_test, baseline_predictions)
    )

    print(f"\n--- {company.upper()} REGRESSION ---")

    print(f"Training observations: {len(train)}")
    print(f"Testing observations: {len(test)}")
    print(f"Coefficient: {model.coef_[0]:.4f}")
    print(f"Intercept: {model.intercept_:.4f}")
    print(f"MAE: {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R-squared: {r2:.4f}")
    print(f"Baseline MAE: {baseline_mae:.4f}")
    print(f"Baseline RMSE: {baseline_rmse:.4f}")

    # store model evaluation results
    model_results.append({
        "company": company,
        "training_observations": len(train),
        "testing_observations": len(test),
        "coefficient": model.coef_[0],
        "intercept": model.intercept_,
        "mae": mae,
        "rmse": rmse,
        "r_squared": r2,
        "baseline_mae": baseline_mae,
        "baseline_rmse": baseline_rmse
    })

    results = pd.DataFrame({
        "company": company,
        "fiscal_year": test["fiscal_year"],
        "calendar_year": test["calendar_year"],
        "actual_revenue_growth": y_test,
        "predicted_revenue_growth": predictions,
        "baseline_revenue_growth": baseline_predictions
    })

    prediction_results.append(results)

    print("\nActual vs Predicted:")
    print(results.round(3).to_string(index=False))

    # VISUALIZE REGRESSION RESULTS

    plt.figure(figsize=(10, 6))

    plt.plot(
        test["calendar_year"],
        y_test,
        marker="o",
        label="Actual Revenue Growth"
    )

    plt.plot(
        test["calendar_year"],
        predictions,
        marker="s",
        linestyle="--",
        label="Predicted Revenue Growth"
    )

    plt.plot(
        test["calendar_year"],
        baseline_predictions,
        linestyle=":",
        label="Historical Mean Baseline"
    )

    plt.axhline(0, color="gray", linestyle="--")

    plt.title(f"{company}: Revenue Growth Regression")
    plt.xlabel("Calendar Year")
    plt.ylabel("Revenue Growth (%)")
    plt.xticks(test["calendar_year"])
    plt.legend()
    plt.tight_layout()

    filename = company.lower().replace(" ", "_")

    plt.savefig(
        visualizations_dir / f"{filename}_regression.png",
        dpi=300
    )

    plt.close()

# export

model_summary = pd.DataFrame(model_results)

model_summary.to_csv(
    cleaned_dir / "retailer_regression_summary.csv",
    index=False
)

all_predictions = pd.concat(
    prediction_results,
    ignore_index=True
)

all_predictions.to_csv(
    cleaned_dir / "retailer_regression_predictions.csv",
    index=False
)

print("\n--- RETAILER MODEL COMPARISON ---")
print(model_summary.round(3).to_string(index=False))

print("\nRetailer regression analysis completed.")