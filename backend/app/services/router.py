import math
import json
import os
import requests
from typing import Tuple, Optional
from app.config import settings

LANDMARKS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "landmarks.json")

def load_landmarks():
    try:
        with open(LANDMARKS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

LANDMARKS = load_landmarks()


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great circle distance between two points in kilometers."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def find_coordinates(place_name: str) -> Optional[Tuple[float, float, str]]:
    """
    Fuzzy matches place_name against Indian cities and landmarks.
    Returns (lat, lng, matched_name) or None.
    """
    clean_query = place_name.lower().strip()
    landmarks = load_landmarks()
    
    # 1. Exact city name match or landmark ID
    for item in landmarks:
        if clean_query == item["name"].lower() or clean_query == item["city"].lower():
            return (item["lat"], item["lng"], item["name"])
        if clean_query in item["name"].lower() or item["id"].lower() == clean_query:
            return (item["lat"], item["lng"], item["name"])
    
    # 2. Tokenized word overlap
    query_tokens = set(clean_query.replace(",", " ").replace("-", " ").replace("(", " ").replace(")", " ").split())
    best_match = None
    max_overlap = 0
    for item in landmarks:
        name_tokens = set(item["name"].lower().replace(",", " ").replace("-", " ").replace("(", " ").replace(")", " ").split())
        overlap = len(query_tokens.intersection(name_tokens))
        if overlap > max_overlap:
            max_overlap = overlap
            best_match = item
            
    if best_match and max_overlap >= 1:
        return (best_match["lat"], best_match["lng"], best_match["name"])
        
    # 3. Known major Indian metro coordinates lookup dictionary (instant offline fallback)
    city_dict = {
        "delhi": (28.6139, 77.2090, "Delhi, India"),
        "new delhi": (28.6139, 77.2090, "New Delhi, India"),
        "mumbai": (19.0760, 72.8777, "Mumbai, Maharashtra"),
        "bombay": (19.0760, 72.8777, "Mumbai, Maharashtra"),
        "bangalore": (12.9716, 77.5946, "Bengaluru, Karnataka"),
        "bengaluru": (12.9716, 77.5946, "Bengaluru, Karnataka"),
        "jaipur": (26.9124, 75.7873, "Jaipur, Rajasthan"),
        "hyderabad": (17.3850, 78.4867, "Hyderabad, Telangana"),
        "pune": (18.5204, 73.8567, "Pune, Maharashtra"),
        "kolkata": (22.5726, 88.3639, "Kolkata, West Bengal"),
        "chennai": (13.0827, 80.2707, "Chennai, Tamil Nadu"),
        "gurgaon": (28.4595, 77.0266, "Gurugram, Haryana"),
        "gurugram": (28.4595, 77.0266, "Gurugram, Haryana"),
        "noida": (28.5355, 77.3910, "Noida, Uttar Pradesh"),
        "chandigarh": (30.7333, 76.7794, "Chandigarh"),
        "ahmedabad": (23.0225, 72.5714, "Ahmedabad, Gujarat"),
        "lucknow": (26.8467, 80.9462, "Lucknow, Uttar Pradesh"),
        "goa": (15.2993, 74.1240, "Goa, India"),
        "agra": (27.1767, 78.0081, "Agra, Uttar Pradesh"),
        "indore": (22.7196, 75.8577, "Indore, Madhya Pradesh"),
        "kochi": (9.9312, 76.2673, "Kochi, Kerala"),
        "railway station": (28.6430, 77.2194, "New Delhi Railway Station"),
        "airport": (28.5562, 77.1000, "Indira Gandhi International Airport"),
    }
    
    for key, (lat, lng, name) in city_dict.items():
        if key in clean_query:
            return (lat, lng, name)

    # 4. Fallback to OpenStreetMap Nominatim for arbitrary locations
    try:
        url = f"https://nominatim.openstreetmap.org/search?q={requests.utils.quote(place_name + ', India')}&format=json&limit=1"
        resp = requests.get(url, headers={"User-Agent": "FareWiseAI/1.0"}, timeout=2.5)
        if resp.status_code == 200 and resp.json():
            data = resp.json()[0]
            return (float(data["lat"]), float(data["lon"]), data["display_name"].split(",")[0])
    except Exception:
        pass

    return None


def calculate_route(origin_query: str, dest_query: str) -> dict:
    """
    Calculates driving route between origin and destination.
    Uses OSRM API with resilient fallback to Haversine + road circuity.
    """
    orig_coords = find_coordinates(origin_query)
    dest_coords = find_coordinates(dest_query)

    if not orig_coords and not dest_coords:
        return {
            "origin_name": origin_query.strip().title(),
            "destination_name": dest_query.strip().title(),
            "distance_km": 10.5,
            "duration_min": 28.0,
            "is_intercity": False,
            "routing_source": "synthetic_estimate",
            "origin_coords": {"lat": 28.6139, "lng": 77.2090},
            "dest_coords": {"lat": 28.5355, "lng": 77.3910}
        }
    elif not orig_coords:
        orig_coords = (dest_coords[0] + 0.08, dest_coords[1] - 0.05, origin_query.strip().title())
    elif not dest_coords:
        dest_coords = (orig_coords[0] - 0.09, orig_coords[1] + 0.06, dest_query.strip().title())

    lat1, lon1, orig_name = orig_coords
    lat2, lon2, dest_name = dest_coords

    crow_dist = haversine_distance(lat1, lon1, lat2, lon2)
    is_intercity = crow_dist > 50.0

    # Attempt real OSRM query
    try:
        osrm_endpoint = f"{settings.OSRM_API_URL}/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=false"
        resp = requests.get(osrm_endpoint, timeout=3.0)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("code") == "Ok" and data.get("routes"):
                route = data["routes"][0]
                distance_km = round(route["distance"] / 1000.0, 1)
                duration_min = round(route["duration"] / 60.0, 1)
                return {
                    "origin_name": orig_name,
                    "destination_name": dest_name,
                    "distance_km": max(1.0, distance_km),
                    "duration_min": max(3.0, duration_min),
                    "is_intercity": is_intercity,
                    "routing_source": "OSRM (OpenStreetMap)",
                    "origin_coords": {"lat": lat1, "lng": lon1},
                    "dest_coords": {"lat": lat2, "lng": lon2}
                }
    except Exception:
        pass

    # Haversine fallback with realistic road factor
    # Long distance highways have lower tortuosity (~1.20x) than city streets (~1.32x)
    circuity = 1.20 if is_intercity else 1.32
    road_dist = max(1.2, round(crow_dist * circuity, 1))

    # Speed: Highway ~65 km/h, Urban ~22 km/h
    avg_speed = 65.0 if is_intercity else 22.0
    est_duration = max(4.0, round((road_dist / avg_speed) * 60.0, 1))

    return {
        "origin_name": orig_name,
        "destination_name": dest_name,
        "distance_km": road_dist,
        "duration_min": est_duration,
        "is_intercity": is_intercity,
        "routing_source": "Haversine with Highway/Urban Circuity",
        "origin_coords": {"lat": lat1, "lng": lon1},
        "dest_coords": {"lat": lat2, "lng": lon2}
    }
