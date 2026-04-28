import os
import httpx
import polyline
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List

from .vision import ThreatAssessment
from services.firebase_client import push_route_update

router = APIRouter()

logger = logging.getLogger(__name__)

class RoutePoint(BaseModel):
    lat: float
    lng: float

class RouteUpdateResponse(BaseModel):
    original_threat: ThreatAssessment
    new_route: str = Field(..., description="Description of the alternative route.")
    cost_saved_in_inr: float = Field(..., description="Estimated cost saved in INR by taking the detour.")
    delay_in_minutes: int = Field(..., description="Estimated delay in minutes due to the detour.")
    points: List[RoutePoint] = Field(..., description="List of latitude/longitude points for the detour.")

@router.post("/calculate-detour", response_model=RouteUpdateResponse)
async def calculate_detour(assessment: ThreatAssessment) -> RouteUpdateResponse:
    """Calculate an alternative route based on a detected threat.
    
    This function simulates a Google Maps Fleet Engine detour calculation.

    Args:
        assessment (ThreatAssessment): The detected threat requiring a detour.

    Returns:
        RouteUpdateResponse: The newly calculated route details.
    """
    try:
        # Simulate Google Maps Fleet Engine logic for calculating a detour based on threat severity.
        if assessment.severity == "Critical":
            new_route = f"Rerouted via National Highway bypass due to Critical {assessment.threat_type}."
            cost_saved = 15000.0  # High cost saving from avoiding severe damage or delay
            delay = 120
        elif assessment.severity == "High":
            new_route = f"Rerouted via State Highway alternative due to High {assessment.threat_type}."
            cost_saved = 5000.0
            delay = 45
        elif assessment.severity == "Medium":
            new_route = f"Minor local detour due to Medium {assessment.threat_type}."
            cost_saved = 1000.0
            delay = 15
        else:
            new_route = f"Proceeding with caution on original route despite Low {assessment.threat_type}."
            cost_saved = 0.0
            delay = 5

        base_lat = assessment.latitude if assessment.latitude is not None else 18.84
        base_lng = assessment.longitude if assessment.longitude is not None else 73.45
        
        detour_points = []
        api_key = os.environ.get("GOOGLE_MAPS_API_KEY")
        if api_key:
            # Call Google Maps Directions API to get a real detour route (Mumbai to Pune avoiding highways)
            url = f"https://maps.googleapis.com/maps/api/directions/json?origin=19.0760,72.8777&destination=18.5204,73.8567&avoid=highways&key={api_key}"
            async with httpx.AsyncClient() as client:
                resp = await client.get(url)
                data = resp.json()
                if data.get("routes"):
                    encoded_polyline = data["routes"][0]["overview_polyline"]["points"]
                    decoded = polyline.decode(encoded_polyline)
                    detour_points = [RoutePoint(lat=lat, lng=lng) for lat, lng in decoded]
        
        # Fallback if API fails or key is missing
        if not detour_points:
            detour_points = [
                RoutePoint(lat=base_lat - 0.1, lng=base_lng - 0.1),
                RoutePoint(lat=base_lat - 0.05, lng=base_lng + 0.1),
                RoutePoint(lat=base_lat + 0.1, lng=base_lng + 0.15),
                RoutePoint(lat=base_lat + 0.15, lng=base_lng - 0.05),
            ]

        route_response = RouteUpdateResponse(
            original_threat=assessment,
            new_route=new_route,
            cost_saved_in_inr=cost_saved,
            delay_in_minutes=delay,
            points=detour_points
        )
        
        # Support both Pydantic V1 and V2 for payload dumping
        try:
            payload = route_response.model_dump()
        except AttributeError:
            payload = route_response.dict()

        # Push to Firebase
        await push_route_update(payload)
        
        return route_response

    except Exception as exc:
        logger.exception("Error calculating detour")
        raise HTTPException(status_code=500, detail=str(exc))
