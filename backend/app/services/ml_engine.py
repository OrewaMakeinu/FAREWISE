"""
FareWise AI - Machine Learning Surge & Forecast Engine
Loads trained Random Forest regressor, executes batch predictions across
platforms, and generates 12-hour temporal fare curves.
"""

import os
import joblib
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any

from app.config import settings
from app.services.pricing import RATE_CARDS, calculate_platform_fare
from app.services.router import calculate_route

# Global model cache
_MODEL_ARTIFACT = None


def get_model():
    """Lazy loader for trained ML artifact."""
    global _MODEL_ARTIFACT
    if _MODEL_ARTIFACT is None:
        if os.path.exists(settings.MODEL_PATH):
            _MODEL_ARTIFACT = joblib.load(settings.MODEL_PATH)
            print(f"ML surge model loaded successfully from: {settings.MODEL_PATH}")
        else:
            print(f"WARNING: Model not found at {settings.MODEL_PATH}. Generating fallback on-the-fly.")
            # Trigger quick train if needed
            from ml.train import train_surge_model
            _MODEL_ARTIFACT = train_surge_model(model_output_path=settings.MODEL_PATH)
    return _MODEL_ARTIFACT


def predict_batch_surge(
    combinations: List[Dict[str, Any]],
    hour: int,
    day_of_week: int,
    is_raining: int = 0,
    rain_intensity: float = 0.0
) -> List[float]:
    """Runs high-speed ML inference for multiple (platform, vehicle) combinations."""
    artifact = get_model()
    pipeline = artifact["model_pipeline"]
    feature_cols = artifact["feature_cols"]

    is_weekend = 1 if day_of_week in [5, 6] else 0

    rows = []
    for item in combinations:
        rows.append({
            "platform": item["platform"],
            "vehicle": item["vehicle"],
            "hour_of_day": hour,
            "day_of_week": day_of_week,
            "is_weekend": is_weekend,
            "is_raining": is_raining,
            "rain_intensity": rain_intensity
        })

    df = pd.DataFrame(rows)
    preds = pipeline.predict(df[feature_cols])
    preds = np.clip(preds, 1.0, 2.5)
    return [round(float(p), 2) for p in preds]


def compare_all_rides(
    origin: str,
    destination: str,
    target_dt: datetime = None,
    is_raining: bool = False,
    rain_intensity: float = 0.0
) -> Dict[str, Any]:
    """
    Computes route metrics and predicts fares for every platform and category.
    Returns sorted comparison cards, cheapest recommendation, and overall summary.
    """
    if target_dt is None:
        target_dt = datetime.now()

    route = calculate_route(origin, destination)
    dist_km = route["distance_km"]
    dur_min = route["duration_min"]

    hour = target_dt.hour
    dow = target_dt.weekday()

    # Collect all available options across Rapido, Uber, Ola
    combos = []
    for plat, vehicles in RATE_CARDS.items():
        for veh in vehicles.keys():
            combos.append({"platform": plat, "vehicle": veh})

    # Predict surge multipliers in a single ML batch
    surges = predict_batch_surge(
        combos,
        hour=hour,
        day_of_week=dow,
        is_raining=1 if is_raining else 0,
        rain_intensity=rain_intensity if is_raining else 0.0
    )

    results = []
    for item, surge in zip(combos, surges):
        fare_details = calculate_platform_fare(
            platform=item["platform"],
            vehicle=item["vehicle"],
            distance_km=dist_km,
            duration_min=dur_min,
            surge_multiplier=surge
        )
        results.append(fare_details)

    # Sort results by fare ascending
    results.sort(key=lambda x: x["estimated_fare"])

    # Categorize by vehicle mode
    by_category = {
        "Bike Taxi": [r for r in results if r["category"] == "Bike Taxi"],
        "Auto": [r for r in results if r["category"] == "Auto"],
        "Mini Cab": [r for r in results if r["category"] == "Mini Cab"],
        "Sedan": [r for r in results if r["category"] == "Sedan"]
    }

    # Best recommendations
    cheapest_overall = results[0]
    cheapest_auto = by_category["Auto"][0] if by_category["Auto"] else None
    cheapest_cab = by_category["Mini Cab"][0] if by_category["Mini Cab"] else None

    return {
        "route": route,
        "query_time": target_dt.strftime("%Y-%m-%d %I:%M %p"),
        "is_raining": is_raining,
        "all_options": results,
        "by_category": by_category,
        "recommendations": {
            "cheapest_overall": cheapest_overall,
            "cheapest_auto": cheapest_auto,
            "cheapest_cab": cheapest_cab
        }
    }


def generate_12hour_forecast(
    origin: str,
    destination: str,
    start_dt: datetime = None,
    is_raining: bool = False
) -> Dict[str, Any]:
    """
    Generates 12-hour hourly price predictions (T+0 to T+12)
    across Bike, Auto, Mini Cab, and Sedan to identify the cheapest time window.
    """
    if start_dt is None:
        start_dt = datetime.now()

    route = calculate_route(origin, destination)
    dist_km = route["distance_km"]
    dur_min = route["duration_min"]

    categories = ["Bike Taxi", "Auto", "Mini Cab", "Sedan"]
    # Reference platform per mode for the chart baseline
    ref_map = {
        "Bike Taxi": ("rapido", "bike"),
        "Auto": ("uber", "auto"),
        "Mini Cab": ("uber", "cab"),
        "Sedan": ("ola", "sedan")
    }

    hourly_timeline = []
    
    for h_offset in range(13):
        slot_dt = start_dt + timedelta(hours=h_offset)
        slot_hour = slot_dt.hour
        slot_dow = slot_dt.weekday()

        combos = [{"platform": plat, "vehicle": veh} for plat, veh in ref_map.values()]
        
        # Hourly simulated rain (assume active rain tapers off after 2 hours)
        slot_rain = 1 if (is_raining and h_offset <= 2) else 0
        slot_rain_int = 0.7 if slot_rain else 0.0

        surges = predict_batch_surge(combos, slot_hour, slot_dow, slot_rain, slot_rain_int)

        slot_data = {
            "time_label": slot_dt.strftime("%I %p").lstrip("0"),
            "hour_24": slot_hour,
            "offset_hours": h_offset,
            "is_peak": (8 <= slot_hour <= 11) or (17 <= slot_hour <= 21),
            "surges": {}
        }

        for (cat, (plat, veh)), surge in zip(ref_map.items(), surges):
            calc = calculate_platform_fare(plat, veh, dist_km, dur_min, surge)
            slot_data[cat] = calc["estimated_fare"]
            slot_data["surges"][cat] = surge

        hourly_timeline.append(slot_data)

    # Calculate optimal windows
    current_cab_price = hourly_timeline[0]["Mini Cab"]
    min_cab_slot = min(hourly_timeline, key=lambda x: x["Mini Cab"])
    cab_savings = max(0, current_cab_price - min_cab_slot["Mini Cab"])

    current_auto_price = hourly_timeline[0]["Auto"]
    min_auto_slot = min(hourly_timeline, key=lambda x: x["Auto"])
    auto_savings = max(0, current_auto_price - min_auto_slot["Auto"])

    return {
        "route": route,
        "forecast_timeline": hourly_timeline,
        "insights": {
            "current_time": start_dt.strftime("%I:%M %p"),
            "best_window_cab": {
                "time": min_cab_slot["time_label"],
                "offset_hours": min_cab_slot["offset_hours"],
                "price": min_cab_slot["Mini Cab"],
                "savings": cab_savings,
                "surge": min_cab_slot["surges"]["Mini Cab"]
            },
            "best_window_auto": {
                "time": min_auto_slot["time_label"],
                "offset_hours": min_auto_slot["offset_hours"],
                "price": min_auto_slot["Auto"],
                "savings": auto_savings,
                "surge": min_auto_slot["surges"]["Auto"]
            }
        }
    }
