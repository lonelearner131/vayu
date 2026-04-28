import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator, ConfigDict, alias_generators
from typing import List, Literal, Optional

# Vertex AI Gemini imports
from vertexai.generative_models import GenerativeModel, GenerationConfig

# Initialize Vertex AI with API key from .env (runs once at import time)
from services import vertexai_client  # noqa: F401
from services.firebase_client import push_threat_alert

router = APIRouter()

logger = logging.getLogger(__name__)

class ThreatAssessment(BaseModel):
    """Schema for the AI's threat assessment response."""
    model_config = ConfigDict(populate_by_name=True, alias_generator=alias_generators.to_camel)

    threat_detected: bool = Field(..., description="Whether a threat was detected in the video.")
    threat_type: str = Field(..., description="Type of threat (e.g., flood, roadblock, landslide).")
    severity: Literal["Low", "Medium", "High", "Critical"] = Field(
        ..., description="Severity level of the identified threat."
    )
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score between 0 and 1.")
    recommended_action: str = Field(..., description="Suggested mitigation or response action.")
    latitude: Optional[float] = Field(None, description="Latitude of the detected threat.")
    longitude: Optional[float] = Field(None, description="Longitude of the detected threat.")

    @validator("confidence_score")
    def validate_confidence(cls, v: float) -> float:
        if not (0.0 <= v <= 1.0):
            raise ValueError("confidence_score must be between 0 and 1")
        return v

class VisionRequest(BaseModel):
    video_uri: str = Field(..., description="Google Cloud Storage URI of the video to analyze.")

@router.post("/analyze-feed", response_model=ThreatAssessment)
async def analyze_feed(request: VisionRequest) -> ThreatAssessment:
    """Analyze a video feed using Gemini to detect logistics‑related threats.

    Args:
        request (VisionRequest): Payload containing the GCS video URI.

    Returns:
        ThreatAssessment: Structured assessment of any detected threat.
    """
    try:
        # Initialize Gemini model
        model = GenerativeModel("gemini-1.5-pro-preview-0409")
        prompt = (
            f"You are an autonomous logistics security AI for India. Analyze the video at {request.video_uri} "
            "and identify any supply chain disruptions such as floods, roadblocks, landslides, or other hazards. "
            "Return a JSON object that matches the ThreatAssessment schema."
        )
        generation_config = GenerationConfig(response_mime_type="application/json")
        response = model.generate_content(
            prompt,
            generation_config=generation_config,
        )
        # The response should be a JSON string; parse it into the Pydantic model
        json_str = response.text
        # Support both Pydantic V1 and V2
        try:
            assessment = ThreatAssessment.model_validate_json(json_str)
            payload = assessment.model_dump()
        except AttributeError:
            assessment = ThreatAssessment.parse_raw(json_str)
            payload = assessment.dict()
            
        # Push to Firebase
        await push_threat_alert(payload)
        
        return assessment
    except Exception as exc:
        logger.exception("Error during vision analysis")
        raise HTTPException(status_code=500, detail=str(exc))
