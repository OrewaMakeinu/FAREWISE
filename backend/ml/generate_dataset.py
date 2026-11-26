"""
FareWise AI - Synthetic Ride Dataset Generator
Simulates 30 days of multi-platform ride hailing data in India
(Rapido, Uber, Ola across Bike, Auto, Cab Mini, Sedan)
Captures rush hour surges, rain impact, weekend dynamics, and platform fee structures.
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Seed for reproducibility
np.random.seed(42)
random.seed(42)

# Rate cards per platform & vehicle (in INR)
# Format: (base_fare, base_km, per_km, per_min, platform_fee, min_fare)
RATE_CARDS = {
    "rapido": {
        "bike": (20.0, 1.5, 7.5, 0.5, 3.0, 25.0),
        "auto": (30.0, 1.8, 12.0, 0.8, 4.0, 35.0),
        "cab":  (55.0, 2.0, 14.0, 1.0, 10.0, 70.0),
    },
    "uber": {
        "bike":  (25.0, 1.5, 8.5, 0.6, 5.0, 30.0),
        "auto":  (35.0, 1.8, 13.0, 0.9, 5.0, 40.0),
        "cab":   (65.0, 2.0, 15.5, 1.2, 15.0, 80.0),
        "sedan": (85.0, 2.0, 19.0, 1.5, 20.0, 110.0),
    },
    "ola": {
        "bike":  (25.0, 1.5, 8.0, 0.6, 5.0, 30.0),
        "auto":  (35.0, 1.8, 12.5, 0.8, 5.0, 40.0),
        "cab":   (60.0, 2.0, 15.0, 1.1, 15.0, 75.0),
        "sedan": (90.0, 2.0, 19.5, 1.5, 20.0, 115.0),
    }
}

# Base vehicle speeds (km/h) in normal conditions
AVG_SPEEDS = {
    "bike": 26.0,
    "auto": 20.0,
    "cab": 18.0,
    "sedan": 18.0
}


def compute_base_fare(platform: str, vehicle: str, distance_km: float, duration_min: float) -> tuple[float, float]:
    """Computes deterministic base fare and minimum fare."""
    card = RATE_CARDS[platform][vehicle]
    base_fare, base_km, per_km, per_min, plat_fee, min_fare = card

    extra_km = max(0.0, distance_km - base_km)
    raw_fare = base_fare + (extra_km * per_km) + (duration_min * per_min) + plat_fee
    return raw_fare, min_fare


def calculate_surge_multiplier(
    hour: int,
    day_of_week: int,
    is_raining: int,
    rain_intensity: float,
    platform: str,
    vehicle: str
) -> float:
    """
    Calculates dynamic surge multiplier based on temporal demand patterns,
    weather conditions, and platform/vehicle elasticities.
    """
    is_weekend = 1 if day_of_week in [5, 6] else 0
    surge = 1.0

    # 1. Temporal Rush Hours
    if not is_weekend:
        # Weekday Morning Peak: 8:00 AM - 11:30 AM (Apex at 9:30 AM)
        if 8 <= hour <= 11:
            peak_factor = 1.0 - (abs(hour - 9.5) / 2.5)  # 0 to 1
            surge += 0.55 * max(0.0, peak_factor)
        # Weekday Evening Peak: 17:30 - 21:30 (Apex at 19:00)
        elif 17 <= hour <= 21:
            peak_factor = 1.0 - (abs(hour - 19.0) / 3.0)
            surge += 0.65 * max(0.0, peak_factor)
        # Late Night: 23:00 - 02:00
        elif hour >= 23 or hour <= 2:
            surge += 0.25
        # Afternoon off-peak discount / base
        elif 12 <= hour <= 16:
            surge += 0.0
    else:
        # Weekend Peak: Saturday/Sunday afternoon/evening outings (13:00 - 23:00)
        if 13 <= hour <= 17:
            surge += 0.20
        elif 18 <= hour <= 23:
            surge += 0.45
        elif 0 <= hour <= 3:
            # Late night party return surge
            surge += 0.35

    # 2. Weather & Rain surge (drivers seek shelter, cab demand skyrockets)
    if is_raining:
        weather_surge = 0.25 + (0.35 * rain_intensity)
        # Cabs have much higher surge during rain as 2-wheelers cannot operate safely
        if vehicle in ["cab", "sedan"]:
            weather_surge *= 1.35
        elif vehicle == "bike":
            weather_surge *= 0.6  # Bike demand falls or drivers go offline
        surge += weather_surge

    # 3. Platform & Vehicle-specific elasticity
    if platform == "rapido":
        if vehicle == "bike":
            # Rapido keeps bike surge heavily controlled
            surge = min(surge, 1.45)
    elif platform in ["uber", "ola"]:
        if vehicle in ["cab", "sedan"] and surge > 1.2:
            # High-end cabs surge aggressively in peak demand
            surge *= 1.10

    # 4. Small stochastic market variation (+- 0.04)
    noise = np.random.normal(0.0, 0.03)
    surge += noise

    # Bound surge between 1.0x and 2.5x
    return float(np.clip(round(surge, 2), 1.0, 2.5))


def generate_ride_dataset(num_samples: int = 35000, output_path: str = "dataset.csv") -> pd.DataFrame:
    """Generates synthetic dataset spanning 30 days of ride requests."""
    print(f"Generating {num_samples} simulated rides across 30 days...")

    start_date = datetime(2026, 10, 27, 0, 0, 0)
    records = []

    platforms = ["rapido", "uber", "ola"]

    # Pre-simulate rain periods across 30 days (simulate 8 rain events lasting 2-5 hours)
    rain_schedule = {}
    for day in range(30):
        # 25% chance of rain on any given day
        if random.random() < 0.25:
            rain_start_hour = random.randint(14, 21)
            duration_hours = random.randint(2, 4)
            intensity = round(random.uniform(0.4, 1.0), 2)
            for h in range(rain_start_hour, min(24, rain_start_hour + duration_hours)):
                rain_schedule[(day, h)] = intensity

    for i in range(num_samples):
        # Random timestamp over the 30-day window
        day_offset = random.randint(0, 29)
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)
        sample_time = start_date + timedelta(days=day_offset, hours=hour, minutes=minute)
        day_of_week = sample_time.weekday()
        is_weekend = 1 if day_of_week in [5, 6] else 0

        # Platform & vehicle choice
        platform = random.choice(platforms)
        vehicle = random.choice(list(RATE_CARDS[platform].keys()))

        # Trip distance: log-normal distribution with mean ~ 8 km, range 1 - 38 km
        distance_km = round(float(np.clip(np.random.lognormal(mean=2.0, sigma=0.6), 1.0, 38.0)), 2)

        # Weather check
        rain_intensity = rain_schedule.get((day_offset, hour), 0.0)
        is_raining = 1 if rain_intensity > 0 else 0

        # Traffic factor slows speeds during rush hours & rain
        traffic_factor = 1.0
        if not is_weekend and (8 <= hour <= 11 or 17 <= hour <= 21):
            traffic_factor = random.uniform(0.55, 0.75) # 25-45% slower
        elif is_weekend and (18 <= hour <= 22):
            traffic_factor = random.uniform(0.65, 0.85)

        if is_raining:
            traffic_factor *= 0.80

        effective_speed = AVG_SPEEDS[vehicle] * traffic_factor
        duration_min = round(float((distance_km / effective_speed) * 60.0), 1)

        # Base pricing
        raw_fare, min_fare = compute_base_fare(platform, vehicle, distance_km, duration_min)

        # Dynamic surge multiplier
        surge_mult = calculate_surge_multiplier(
            hour=hour,
            day_of_week=day_of_week,
            is_raining=is_raining,
            rain_intensity=rain_intensity,
            platform=platform,
            vehicle=vehicle
        )

        # Final fare with surge, min_fare guard, and 5% GST
        surged_base = max(min_fare, raw_fare * surge_mult)
        final_fare_inr = round(surged_base * 1.05, 1)

        records.append({
            "timestamp": sample_time.strftime("%Y-%m-%d %H:%M:%S"),
            "platform": platform,
            "vehicle": vehicle,
            "distance_km": distance_km,
            "duration_min": duration_min,
            "hour_of_day": hour,
            "day_of_week": day_of_week,
            "is_weekend": is_weekend,
            "is_raining": is_raining,
            "rain_intensity": rain_intensity,
            "surge_multiplier": surge_mult,
            "base_fare_inr": round(raw_fare, 1),
            "final_fare_inr": final_fare_inr
        })

    df = pd.DataFrame(records)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Dataset saved to '{output_path}' with {len(df)} rows.")
    return df


if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    out_file = os.path.join(current_dir, "dataset.csv")
    generate_ride_dataset(num_samples=40000, output_path=out_file)
