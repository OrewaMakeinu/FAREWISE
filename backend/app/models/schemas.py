from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class RouteRequest(BaseModel):
    origin: str = Field(..., example="Delhi")
    destination: str = Field(..., example="Mumbai")
    is_raining: bool = Field(default=False, example=False)
    booking_time: Optional[str] = Field(default=None, example="21:00")
    booking_date: Optional[str] = Field(default=None, example="2026-11-26")


class ForecastRequest(BaseModel):
    origin: str = Field(..., example="Connaught Place")
    destination: str = Field(..., example="Airport")
    is_raining: bool = Field(default=False, example=False)
    start_time: Optional[str] = Field(default=None, example="21:00")
    start_date: Optional[str] = Field(default=None, example="2026-11-26")


class ChatRequest(BaseModel):
    message: str = Field(..., example="Cheapest way from Delhi to Mumbai at 9 PM?")


class LocationItem(BaseModel):
    id: str
    city: str
    name: str
    lat: float
    lng: float
