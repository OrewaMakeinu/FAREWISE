"""
FareWise AI - Integration Test Suite
Tests all REST endpoints, routing, surge prediction, and chatbot responses.
"""

import sys
import os
import json

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    print("\n--- 1. Testing /api/health ---")
    resp = client.get("/api/health")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    data = resp.json()
    print("Response:", data)
    assert data["status"] == "healthy"
    print("PASS: Healthcheck is healthy.")


def test_locations():
    print("\n--- 2. Testing /api/locations ---")
    resp = client.get("/api/locations")
    assert resp.status_code == 200
    locations = resp.json().get("data", [])
    print(f"Loaded {len(locations)} landmarks.")
    assert len(locations) > 0
    print(f"Sample landmark: {locations[0]['name']} ({locations[0]['city']})")
    print("PASS: Landmarks endpoint functional.")


def test_route_estimate():
    print("\n--- 3. Testing /api/routes/estimate ---")
    payload = {
        "origin": "Malviya Nagar",
        "destination": "New Delhi Railway Station",
        "is_raining": False
    }
    resp = client.post("/api/routes/estimate", json=payload)
    assert resp.status_code == 200, f"Error: {resp.text}"
    body = resp.json()
    assert body["status"] == "success"
    data = body["data"]

    route = data["route"]
    print(f"Route: {route['origin_name']} -> {route['destination_name']}")
    print(f"Distance: {route['distance_km']} km, Duration: {route['duration_min']} mins")

    options = data["all_options"]
    print(f"Total fare options calculated: {len(options)}")
    cheapest = data["recommendations"]["cheapest_overall"]
    print(f"Cheapest Option: {cheapest['display_name']} ({cheapest['category']}) @ Rs {cheapest['estimated_fare']} (Surge: {cheapest['surge_multiplier']}x)")
    
    assert len(options) >= 8, "Expected at least 8 vehicle options across Rapido, Uber, and Ola"
    print("PASS: Fare estimation and comparison matrix verified.")


def test_rain_surge_estimate():
    print("\n--- 4. Testing Rain Surge Impact ---")
    dry_resp = client.post("/api/routes/estimate", json={"origin": "Indiranagar", "destination": "Kempegowda International Airport", "is_raining": False})
    rain_resp = client.post("/api/routes/estimate", json={"origin": "Indiranagar", "destination": "Kempegowda International Airport", "is_raining": True})

    dry_cab = next(o for o in dry_resp.json()["data"]["all_options"] if o["display_name"] == "Uber Go")
    rain_cab = next(o for o in rain_resp.json()["data"]["all_options"] if o["display_name"] == "Uber Go")

    print(f"Dry Uber Go Fare:  Rs {dry_cab['estimated_fare']} (Surge: {dry_cab['surge_multiplier']}x)")
    print(f"Rain Uber Go Fare: Rs {rain_cab['estimated_fare']} (Surge: {rain_cab['surge_multiplier']}x)")
    assert rain_cab["estimated_fare"] > dry_cab["estimated_fare"], "Rain fare should be higher due to rain surge multiplier"
    print("PASS: Rain surge correctly elevated cab prices.")


def test_forecast():
    print("\n--- 5. Testing /api/routes/forecast (12-hour hourly curve) ---")
    payload = {
        "origin": "Cyber Hub, Gurugram",
        "destination": "Connaught Place",
        "is_raining": False
    }
    resp = client.post("/api/routes/forecast", json=payload)
    assert resp.status_code == 200
    data = resp.json()["data"]

    timeline = data["forecast_timeline"]
    print(f"Timeline points generated: {len(timeline)} (T+0 to T+12)")
    assert len(timeline) == 13

    insights = data["insights"]
    best_cab = insights["best_window_cab"]
    print(f"Best Cab Window: {best_cab['time']} with savings of Rs {best_cab['savings']} (Surge: {best_cab['surge']}x)")
    print("PASS: 12-hour surge curve and savings window verified.")


def test_chat():
    print("\n--- 6. Testing /api/chat (Agent Tool Calling) ---")
    query = "Should I book an auto from Malviya Nagar to Railway Station now or wait an hour?"
    resp = client.post("/api/chat", json={"message": query})
    assert resp.status_code == 200
    data = resp.json()["data"]
    
    print("\n[AI Agent Response]:")
    print(data["reply"])
    print("\n[Active Route Synchronized]:", data["active_route"]["origin_name"], "->", data["active_route"]["destination_name"])
    assert "reply" in data and len(data["reply"]) > 50
    assert "comparison_data" in data
    assert "forecast_data" in data
    print("PASS: Conversational chatbot agent with synchronized widget payloads verified.")


if __name__ == "__main__":
    print("==================================================")
    print("      FAREWISE AI INTEGRATION TEST SUITE          ")
    print("==================================================")
    test_health()
    test_locations()
    test_route_estimate()
    test_rain_surge_estimate()
    test_forecast()
    test_chat()
    print("\n==================================================")
    print("        ALL 6 INTEGRATION TESTS PASSED!           ")
    print("==================================================")
