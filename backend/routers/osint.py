import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

# Vertex AI Gemini imports
from vertexai.generative_models import GenerativeModel, GenerationConfig

# Initialize Vertex AI with API key from .env (runs once at import time)
from services import vertexai_client  # noqa: F401
from .vision import ThreatAssessment

# 🔥 The correct, clean imports for our Database and Routing Services
from services.firebase_client import push_threat_alert, push_route_update
from services.routing_service import calculate_smart_detour

router = APIRouter()

logger = logging.getLogger(__name__)

class OsintRequest(BaseModel):
    text_feed: str = Field(..., description="The text content (e.g., tweet, news alert) to analyze.")

@router.post("/analyze-text", response_model=ThreatAssessment)
async def analyze_text(request: OsintRequest) -> ThreatAssessment:
    """Analyze a text feed using Gemini to detect logistics‑related threats.

    Args:
        request (OsintRequest): Payload containing the text feed.

    Returns:
        ThreatAssessment: Structured assessment of any detected threat.
    """
    try:
        model = GenerativeModel("gemini-2.5-flash")
        prompt = (
            f"You are an autonomous OSINT logistics security AI for India. Analyze the following text feed: "
            f"'{request.text_feed}'\n\n"
            "Identify any potential supply chain disruptions such as floods, roadblocks, strikes, landslides, or other hazards. "
            "Return a JSON object that matches the ThreatAssessment schema."
        )
        generation_config = GenerationConfig(response_mime_type="application/json")
        response = model.generate_content(
            prompt,
            generation_config=generation_config,
        )

        json_str = response.text
        
        # Support both Pydantic V1 and V2
        try:
            assessment = ThreatAssessment.model_validate_json(json_str)
            payload = assessment.model_dump()
        except AttributeError:
            assessment = ThreatAssessment.parse_raw(json_str)
            payload = assessment.dict()
            
        # 🔥 Push the Threat to Firebase
        await push_threat_alert(payload)
        print("🚀 BOMB DROPPED ON REALTIME DATABASE!")

        # 🗺️ THE SMART DETOUR ENGINE
        severity = payload.get("severity", "Unknown")
        if severity in ["Critical", "High"]:
            print(f"🗺️ {severity.upper()} Threat detected! Calculating dynamic detour around threat zone...")
            
            # Ask the routing service to find a safe path around these coordinates
            detour_payload = calculate_smart_detour(
                threat_lat=payload.get("latitude", 18.84),
                threat_lng=payload.get("longitude", 73.45)
            )
            
            # If the engine found a detour, push the new coordinates to Flutter
            if detour_payload:
                await push_route_update(detour_payload)
                print("✅ Reroute coordinates successfully pushed to Flutter!")
        
        return assessment
        
    except Exception as exc:
        logger.exception("Error during OSINT text analysis")
        raise HTTPException(status_code=500, detail=str(exc))