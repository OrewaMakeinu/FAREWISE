"""
FareWise AI - Pricing Engine & Rate Calculation
Applies platform-specific rate slabs, driver platform fees, minimum fares, and GST.
"""

from typing import Dict, Any

# Indian Rate Cards (Rapido, Uber, Ola)
RATE_CARDS = {
    "rapido": {
        "bike": {
            "name": "Rapido Bike",
            "category": "Bike Taxi",
            "base_fare": 20.0,
            "base_km": 1.5,
            "per_km": 7.5,
            "per_min": 0.5,
            "platform_fee": 3.0,
            "min_fare": 25.0,
            "eta_base_min": 3,
            "color": "#F9A825"
        },
        "auto": {
            "name": "Rapido Auto",
            "category": "Auto",
            "base_fare": 30.0,
            "base_km": 1.8,
            "per_km": 12.0,
            "per_min": 0.8,
            "platform_fee": 4.0,
            "min_fare": 35.0,
            "eta_base_min": 5,
            "color": "#F57F17"
        },
        "cab": {
            "name": "Rapido Cab Economy",
            "category": "Mini Cab",
            "base_fare": 55.0,
            "base_km": 2.0,
            "per_km": 14.0,
            "per_min": 1.0,
            "platform_fee": 10.0,
            "min_fare": 70.0,
            "eta_base_min": 7,
            "color": "#E65100"
        }
    },
    "uber": {
        "bike": {
            "name": "Uber Moto",
            "category": "Bike Taxi",
            "base_fare": 25.0,
            "base_km": 1.5,
            "per_km": 8.5,
            "per_min": 0.6,
            "platform_fee": 5.0,
            "min_fare": 30.0,
            "eta_base_min": 4,
            "color": "#212121"
        },
        "auto": {
            "name": "Uber Auto",
            "category": "Auto",
            "base_fare": 35.0,
            "base_km": 1.8,
            "per_km": 13.0,
            "per_min": 0.9,
            "platform_fee": 5.0,
            "min_fare": 40.0,
            "eta_base_min": 6,
            "color": "#37474F"
        },
        "cab": {
            "name": "Uber Go",
            "category": "Mini Cab",
            "base_fare": 65.0,
            "base_km": 2.0,
            "per_km": 15.5,
            "per_min": 1.2,
            "platform_fee": 15.0,
            "min_fare": 80.0,
            "eta_base_min": 6,
            "color": "#000000"
        },
        "sedan": {
            "name": "Uber Premier",
            "category": "Sedan",
            "base_fare": 85.0,
            "base_km": 2.0,
            "per_km": 19.0,
            "per_min": 1.5,
            "platform_fee": 20.0,
            "min_fare": 110.0,
            "eta_base_min": 8,
            "color": "#1A237E"
        }
    },
    "ola": {
        "bike": {
            "name": "Ola Bike",
            "category": "Bike Taxi",
            "base_fare": 25.0,
            "base_km": 1.5,
            "per_km": 8.0,
            "per_min": 0.6,
            "platform_fee": 5.0,
            "min_fare": 30.0,
            "eta_base_min": 4,
            "color": "#2E7D32"
        },
        "auto": {
            "name": "Ola Auto",
            "category": "Auto",
            "base_fare": 35.0,
            "base_km": 1.8,
            "per_km": 12.5,
            "per_min": 0.8,
            "platform_fee": 5.0,
            "min_fare": 40.0,
            "eta_base_min": 5,
            "color": "#388E3C"
        },
        "cab": {
            "name": "Ola Mini",
            "category": "Mini Cab",
            "base_fare": 60.0,
            "base_km": 2.0,
            "per_km": 15.0,
            "per_min": 1.1,
            "platform_fee": 15.0,
            "min_fare": 75.0,
            "eta_base_min": 7,
            "color": "#1B5E20"
        },
        "sedan": {
            "name": "Ola Prime Sedan",
            "category": "Sedan",
            "base_fare": 90.0,
            "base_km": 2.0,
            "per_km": 19.5,
            "per_min": 1.5,
            "platform_fee": 20.0,
            "min_fare": 115.0,
            "eta_base_min": 9,
            "color": "#004D40"
        }
    }
}


def calculate_platform_fare(
    platform: str,
    vehicle: str,
    distance_km: float,
    duration_min: float,
    surge_multiplier: float
) -> Dict[str, Any]:
    """
    Computes deterministic base pricing, applies dynamic surge multiplier,
    minimum fare floor, and 5% transport GST.
    """
    card = RATE_CARDS[platform][vehicle]
    extra_km = max(0.0, distance_km - card["base_km"])
    
    # Distance + duration + platform fee
    base_cost = card["base_fare"] + (extra_km * card["per_km"]) + (duration_min * card["per_min"]) + card["platform_fee"]
    
    # Surged calculation
    surged_fare = base_cost * surge_multiplier
    effective_fare = max(card["min_fare"], surged_fare)
    
    # Add 5% GST
    final_fare = round(effective_fare * 1.05, 0)
    base_unsubsidized = round(base_cost * 1.05, 0)
    savings_vs_peak = max(0, round((effective_fare * 1.05) - base_unsubsidized, 0))

    return {
        "platform": platform,
        "vehicle_key": vehicle,
        "display_name": card["name"],
        "category": card["category"],
        "estimated_fare": int(final_fare),
        "base_fare_inr": int(base_unsubsidized),
        "surge_multiplier": round(surge_multiplier, 2),
        "surge_level": "Normal" if surge_multiplier <= 1.15 else ("Moderate" if surge_multiplier <= 1.5 else "High Surge"),
        "eta_mins": max(2, int(card["eta_base_min"] + (distance_km * 0.4))),
        "color": card["color"]
    }
