import json
import os
from fastapi import APIRouter
from app.services.router import LANDMARKS

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.get("")
async def get_popular_landmarks():
    """Returns curated landmark locations across major Indian metro cities."""
    return {"status": "success", "data": LANDMARKS}
