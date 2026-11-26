"""
FareWise AI - Machine Learning Training Pipeline
Trains a high-performance regression model to forecast dynamic surge multipliers
and computes comprehensive validation metrics (MAE, RMSE, R2, feature importances).
Saves model artifact and preprocessor pipeline via joblib.
"""

import os
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from generate_dataset import generate_ride_dataset


def train_surge_model(dataset_path: str = None, model_output_path: str = None):
    current_dir = os.path.dirname(os.path.abspath(__file__))

    if dataset_path is None:
        dataset_path = os.path.join(current_dir, "dataset.csv")

    if model_output_path is None:
        model_output_path = os.path.join(current_dir, "models", "surge_model.joblib")

    # Generate dataset if it does not exist
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}. Generating now...")
        generate_ride_dataset(num_samples=40000, output_path=dataset_path)

    print(f"Loading dataset from: {dataset_path}")
    df = pd.read_csv(dataset_path)
    print(f"Loaded {len(df)} records. Sample summary:")
    print(df[["platform", "vehicle", "hour_of_day", "is_raining", "surge_multiplier", "final_fare_inr"]].head(3))

    # Feature definitions
    categorical_features = ["platform", "vehicle"]
    numerical_features = ["hour_of_day", "day_of_week", "is_weekend", "is_raining", "rain_intensity"]

    feature_cols = categorical_features + numerical_features
    target_col = "surge_multiplier"

    X = df[feature_cols]
    y = df[target_col]

    # Train / Test split (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, shuffle=True
    )

    print(f"\nTraining set size: {len(X_train)} | Test set size: {len(X_test)}")

    # Preprocessing pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(drop="first", sparse_output=False, handle_unknown="ignore"), categorical_features),
            ("num", "passthrough", numerical_features)
        ]
    )

    # Regressor
    regressor = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        n_jobs=-1,
        random_state=42
    )

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("regressor", regressor)
    ])

    print("\nTraining Random Forest Surge Forecaster...")
    start_t = time.time()
    pipeline.fit(X_train, y_train)
    duration = time.time() - start_t
    print(f"Training completed in {duration:.2f} seconds.")

    # Evaluation on holdout test set
    y_pred = pipeline.predict(X_test)
    y_pred = np.clip(y_pred, 1.0, 2.5)

    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)

    print("\n" + "=" * 50)
    print("      SURGE MULTIPLIER MODEL EVALUATION      ")
    print("=" * 50)
    print(f"Mean Absolute Error (MAE):     {mae:.4f}  (i.e. within ~{mae*100:.1f}% surge accuracy)")
    print(f"Root Mean Squared Error (RMSE): {rmse:.4f}")
    print(f"R² Score (Variance Explained): {r2:.4f}")
    print("=" * 50)

    # Feature Importance analysis
    # Extract feature names after one-hot encoding
    encoded_cat_names = pipeline.named_steps["preprocessor"].named_transformers_["cat"].get_feature_names_out(categorical_features)
    all_feature_names = list(encoded_cat_names) + numerical_features
    importances = pipeline.named_steps["regressor"].feature_importances_

    print("\nTop Surge Driving Features:")
    sorted_idx = np.argsort(importances)[::-1]
    for idx in sorted_idx[:7]:
        print(f" - {all_feature_names[idx]:<25}: {importances[idx]*100:.2f}%")

    # Save model artifact
    os.makedirs(os.path.dirname(model_output_path), exist_ok=True)
    metadata = {
        "model_pipeline": pipeline,
        "feature_cols": feature_cols,
        "target_col": target_col,
        "metrics": {"mae": round(float(mae), 4), "rmse": round(float(rmse), 4), "r2": round(float(r2), 4)},
        "trained_at": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    joblib.dump(metadata, model_output_path)
    print(f"\nModel artifact and metadata saved to: {model_output_path}")

    return metadata


if __name__ == "__main__":
    train_surge_model()
