from datetime import datetime
from fastapi import APIRouter, HTTPException
from app.models.schemas import RouteRequest, ForecastRequest
from app.services.ml_engine import compare_all_rides, generate_12hour_forecast

router = APIRouter(prefix="/routes", tags=["Routes & Pricing"])


def parse_datetime(time_str: str = None, date_str: str = None) -> datetime:
    """Parses user-specified manual booking time and date, defaulting to now."""
    now = datetime.now()
    target_dt = now

    if date_str:
        try:
            parsed_d = datetime.strptime(date_str, "%Y-%m-%d")
            target_dt = target_dt.replace(year=parsed_d.year, month=parsed_d.month, day=parsed_d.day)
        except Exception:
            pass

    if time_str:
        try:
            # Handles "HH:MM" or "HH:MM:SS" or "9 PM"
            time_clean = time_str.strip().upper()
            if "PM" in time_clean or "AM" in time_clean:
                parsed_t = datetime.strptime(time_clean, "%I:%M %p" if ":" in time_clean else "%I %p")
                target_dt = target_dt.replace(hour=parsed_t.hour, minute=parsed_t.minute)
            elif ":" in time_clean:
                parts = time_clean.split(":")
                target_dt = target_dt.replace(hour=int(parts[0]), minute=int(parts[1]))
        except Exception:
            pass

    return target_dt


@router.post("/estimate")
async def estimate_route_fares(req: RouteRequest):
    """
    Computes OSRM driving distance and estimates multi-platform fares
    across Rapido, Uber, and Ola using our trained ML surge model for the chosen time.
    """
    try:
        target_dt = parse_datetime(req.booking_time, req.booking_date)
        data = compare_all_rides(
            origin=req.origin,
            destination=req.destination,
            target_dt=target_dt,
            is_raining=req.is_raining
        )
        return {"status": "success", "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forecast")
async def forecast_surge_curve(req: ForecastRequest):
    """
    Generates next 12-hour hourly price predictions starting from the specified time.
    """
    try:
        start_dt = parse_datetime(req.start_time, req.start_date)
        data = generate_12hour_forecast(
            origin=req.origin,
            destination=req.destination,
            start_dt=start_dt,
            is_raining=req.is_raining
        )
        return {"status": "success", "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
