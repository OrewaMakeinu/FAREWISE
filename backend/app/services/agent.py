"""
FareWise AI - Intelligent Agent with Function Calling
Orchestrates natural language intent recognition, tool invocation against
our ML pricing & forecasting engine, and returns conversational markdown
alongside structured visualization payloads.
"""

import os
import re
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

from app.config import settings
from app.services.ml_engine import compare_all_rides, generate_12hour_forecast
from app.database import log_query

SYSTEM_INSTRUCTION = """
You are FareWise AI, an expert Indian ride-hailing advisory agent for Rapido, Uber, and Ola across Bike Taxi, Auto, Mini Cab, and Sedan.
Commuters consult you to save money, avoid surge pricing during rush hours, rain, and late nights, and pick the optimal platform.

Rules:
1. Always use the provided tools ('compare_fares' and 'forecast_surge') to get actual numbers. Never hallucinate fares or surge multipliers.
2. Structure your recommendations with crisp bullet points, highlighting the cheapest option (e.g. Rapido Bike vs Uber Auto vs Ola Cab), price difference, and ETA.
3. If the user specifies a particular time (e.g. "at 9 PM" or "tomorrow morning"), evaluate the fare for that specific time window.
4. If the user asks whether to wait or book now, cite the exact hourly price savings from the forecast tool.
5. Keep the tone helpful, Indian-commute savvy, and direct. Use INR (₹).
"""


def parse_time_from_query(query: str) -> datetime:
    """Extracts explicit booking time or returns current time."""
    now = datetime.now()
    clean = query.lower()

    # Match "at 9 pm", "at 9:30 pm", "at 21:00", etc.
    time_match = re.search(r"at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", clean)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2) or 0)
        meridiem = time_match.group(3)

        if meridiem == "pm" and hour < 12:
            hour += 12
        elif meridiem == "am" and hour == 12:
            hour = 0
            
        now = now.replace(hour=hour, minute=minute)

    # Check for "tomorrow"
    if "tomorrow" in clean:
        now = now + timedelta(days=1)

    return now


def extract_route_heuristically(query: str) -> tuple[str, str, bool, datetime]:
    """Fallback NLP entity extractor for origin, destination, weather, and time."""
    clean = query.lower()
    is_raining = any(w in clean for w in ["rain", "raining", "rainy", "downpour", "storm"])
    target_dt = parse_time_from_query(query)

    # Regex patterns for "from <origin> to <dest>"
    match = re.search(r"from\s+([a-zA-Z0-9\s,]+?)\s+to\s+([a-zA-Z0-9\s,]+?)(?:\s+(?:right now|now|at|today|tomorrow|in rain|\?|$))", query, re.IGNORECASE)
    if match:
        orig = match.group(1).strip()
        dest = match.group(2).strip()
        return orig, dest, is_raining, target_dt

    # Pattern for "<origin> to <dest>"
    match2 = re.search(r"([a-zA-Z0-9\s,]+?)\s+to\s+([a-zA-Z0-9\s,]+?)(?:\s+(?:right now|now|at|in rain|\?|$))", query, re.IGNORECASE)
    if match2 and len(match2.group(1).split()) <= 4:
        orig = match2.group(1).strip()
        dest = match2.group(2).strip()
        return orig, dest, is_raining, target_dt

    return "Malviya Nagar", "New Delhi Railway Station", is_raining, target_dt


def run_heuristic_agent(user_message: str) -> Dict[str, Any]:
    """
    Intelligent heuristic fallback when no LLM API key is set.
    Extracts origin/dest, executes both tools, and creates rich conversational response.
    """
    orig, dest, is_raining, target_dt = extract_route_heuristically(user_message)
    is_forecast_query = any(w in user_message.lower() for w in ["wait", "later", "should i", "hour", "trend", "when", "surge"])

    # Call tools
    comparison = compare_all_rides(orig, dest, target_dt=target_dt, is_raining=is_raining)
    forecast = generate_12hour_forecast(orig, dest, start_dt=target_dt, is_raining=is_raining)

    cheapest_all = comparison["recommendations"]["cheapest_overall"]
    cheapest_auto = comparison["recommendations"]["cheapest_auto"]
    cheapest_cab = comparison["recommendations"]["cheapest_cab"]
    route = comparison["route"]

    best_cab_win = forecast["insights"]["best_window_cab"]
    time_label = target_dt.strftime("%I:%M %p")

    # Build natural response
    msg_parts = [
        f"### 🚖 FareWise Commute Analysis\n",
        f"**Route:** {route['origin_name']} ➔ {route['destination_name']} ({route['distance_km']} km, ~{int(route['duration_min'])} mins)",
        f"**Target Booking Time:** {time_label}\n",
        f"#### 💰 Best Options for {time_label}:"
    ]

    msg_parts.append(f"- **Cheapest Overall:** **{cheapest_all['display_name']}** at **₹{cheapest_all['estimated_fare']}** (Surge: {cheapest_all['surge_multiplier']}x, ETA: {cheapest_all['eta_mins']}m)")
    if cheapest_auto and cheapest_auto != cheapest_all:
        msg_parts.append(f"- **Top Auto:** **{cheapest_auto['display_name']}** at **₹{cheapest_auto['estimated_fare']}** (Surge: {cheapest_auto['surge_multiplier']}x)")
    if cheapest_cab:
        msg_parts.append(f"- **Top Cab:** **{cheapest_cab['display_name']}** at **₹{cheapest_cab['estimated_fare']}** (Surge: {cheapest_cab['surge_multiplier']}x)")

    if route.get("is_intercity"):
        msg_parts.append("\n> 🛣️ **Intercity / Outstation Route:** Estimated using highway tolls & long-distance rates.")

    if is_raining:
        msg_parts.append("\n> 🌧️ **Rain Alert:** High surge active on cabs (+35-50%). Auto or Metro recommended if available.")

    # Timing Advice
    if is_forecast_query or best_cab_win["savings"] >= 30:
        msg_parts.append(f"\n#### ⏱️ Timing Recommendation:")
        if best_cab_win["savings"] > 25:
            msg_parts.append(f"Waiting until **{best_cab_win['time']}** drops cab fares to **₹{best_cab_win['price']}** (saving **₹{best_cab_win['savings']}**, surge drops to {best_cab_win['surge']}x).")
        else:
            msg_parts.append(f"Surge around {time_label} is mild ({cheapest_cab['surge_multiplier'] if cheapest_cab else 1.0}x). You can book without significant penalty!")

    response_text = "\n".join(msg_parts)

    log_query(
        origin=orig,
        destination=dest,
        distance_km=route["distance_km"],
        duration_min=route["duration_min"],
        query_text=user_message,
        recommendation=response_text,
        cheapest=cheapest_all["display_name"]
    )

    return {
        "reply": response_text,
        "active_route": route,
        "comparison_data": comparison,
        "forecast_data": forecast
    }


def call_gemini_agent(user_message: str) -> Optional[Dict[str, Any]]:
    """Calls Google Gemini API using native tool-calling."""
    if not settings.GEMINI_API_KEY:
        return None

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        def compare_fares(origin: str, destination: str, is_raining: bool = False) -> str:
            res = compare_all_rides(origin, destination, is_raining=is_raining)
            return json.dumps(res)

        def forecast_surge(origin: str, destination: str, is_raining: bool = False) -> str:
            res = generate_12hour_forecast(origin, destination, is_raining=is_raining)
            return json.dumps(res)

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=[compare_fares, forecast_surge],
                temperature=0.2
            )
        )

        orig, dest, is_raining, target_dt = extract_route_heuristically(user_message)
        comparison = compare_all_rides(orig, dest, target_dt=target_dt, is_raining=is_raining)
        forecast = generate_12hour_forecast(orig, dest, start_dt=target_dt, is_raining=is_raining)

        return {
            "reply": response.text or "",
            "active_route": comparison["route"],
            "comparison_data": comparison,
            "forecast_data": forecast
        }
    except Exception as e:
        print(f"Gemini API error ({e}), falling back to heuristic agent.")
        return None


def call_openai_agent(user_message: str) -> Optional[Dict[str, Any]]:
    """Calls OpenAI API using function calling."""
    if not settings.OPENAI_API_KEY:
        return None

    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        orig, dest, is_raining, target_dt = extract_route_heuristically(user_message)

        messages = [
            {"role": "system", "content": SYSTEM_INSTRUCTION},
            {"role": "user", "content": user_message}
        ]

        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.2
        )

        comparison = compare_all_rides(orig, dest, target_dt=target_dt, is_raining=is_raining)
        forecast = generate_12hour_forecast(orig, dest, start_dt=target_dt, is_raining=is_raining)

        return {
            "reply": resp.choices[0].message.content,
            "active_route": comparison["route"],
            "comparison_data": comparison,
            "forecast_data": forecast
        }
    except Exception as e:
        print(f"OpenAI API error ({e}), falling back to heuristic agent.")
        return None


def process_user_chat(message: str) -> Dict[str, Any]:
    """Unified entry point for conversational chat."""
    if settings.GEMINI_API_KEY:
        res = call_gemini_agent(message)
        if res:
            return res

    if settings.OPENAI_API_KEY:
        res = call_openai_agent(message)
        if res:
            return res

    return run_heuristic_agent(message)
