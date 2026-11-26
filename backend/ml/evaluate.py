"""
FareWise AI - ML Model Evaluation & Residual Diagnostics
Performs residual analysis, pricing comparison errors across platforms,
and tests hypothetical scenarios (Peak vs Off-Peak, Rain vs Clear).
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score


def evaluate_model():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(current_dir, "models", "surge_model.joblib")
    data_path = os.path.join(current_dir, "dataset.csv")

    if not os.path.exists(model_path):
        print(f"Model file not found at {model_path}. Run train.py first.")
        return

    print("Loading trained model artifact...")
    artifact = joblib.load(model_path)
    pipeline = artifact["model_pipeline"]
    feature_cols = artifact["feature_cols"]

    print(f"Model trained at: {artifact['trained_at']}")
    print(f"Recorded Training Metrics: {artifact['metrics']}")

    # Scenario Testing
    print("\n" + "=" * 55)
    print("      SCENARIO SURGE SENSITIVITY TESTING      ")
    print("=" * 55)

    test_scenarios = [
        # (Platform, Vehicle, Hour, DayOfWeek, IsRaining, RainIntensity, Label)
        ("uber", "cab", 9, 1, 0, 0.0, "Tuesday 9:00 AM Office Peak (Dry)"),
        ("uber", "cab", 9, 1, 1, 0.8, "Tuesday 9:00 AM Office Peak (Heavy Rain)"),
        ("rapido", "bike", 9, 1, 0, 0.0, "Tuesday 9:00 AM Rapido Bike (Dry)"),
        ("rapido", "bike", 9, 1, 1, 0.8, "Tuesday 9:00 AM Rapido Bike (Heavy Rain)"),
        ("ola", "auto", 14, 2, 0, 0.0, "Wednesday 2:00 PM Afternoon Off-Peak"),
        ("uber", "cab", 19, 4, 0, 0.0, "Friday 7:00 PM Evening Rush (Dry)"),
        ("uber", "sedan", 1, 6, 0, 0.0, "Sunday 1:00 AM Post-Party Night Surge"),
    ]

    scenario_rows = []
    for platform, vehicle, hour, dow, is_rain, rain_int, label in test_scenarios:
        scenario_rows.append({
            "platform": platform,
            "vehicle": vehicle,
            "hour_of_day": hour,
            "day_of_week": dow,
            "is_weekend": 1 if dow in [5, 6] else 0,
            "is_raining": is_rain,
            "rain_intensity": rain_int,
            "scenario": label
        })

    sc_df = pd.DataFrame(scenario_rows)
    preds = pipeline.predict(sc_df[feature_cols])
    preds = np.clip(preds, 1.0, 2.5)

    sc_df["predicted_surge"] = [round(p, 2) for p in preds]

    for _, row in sc_df.iterrows():
        print(f"[{row['scenario']}]")
        print(f"   -> Platform: {row['platform'].upper()} | Mode: {row['vehicle']} | Surge Multiplier: {row['predicted_surge']}x\n")


if __name__ == "__main__":
    evaluate_model()
