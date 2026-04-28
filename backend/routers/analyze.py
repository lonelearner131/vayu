from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List
import json
from vertexai.generative_models import GenerativeModel, Part, GenerationConfig
from services.firebase_client import push_threat_alert # Replace 'services.firebase_service' with your actual file path
router = APIRouter()

# --- PYDANTIC MODELS ---

# The bulletproof Pydantic model we perfected
class ThreatAssessment(BaseModel):
    threat_detected: bool = Field(alias="threatDetected", default=False)
    threat_type: str = Field(alias="threatType", default="Unknown Threat")
    confidence_score: float = Field(alias="confidenceScore", default=0.0)
    recommended_action: str = Field(alias="recommendedAction", default="Proceed with caution.")
    severity: str = Field(alias="severity", default="Unknown")
    latitude: float = Field(default=0.0)
    longitude: float = Field(default=0.0)
    class Config:
        populate_by_name = True

# Request model for Video
class AnalyzeRequest(BaseModel):
    video_uris: List[str] # Expecting Google Cloud Storage URIs (gs://...)

# Request model for Text
class TextAnalyzeRequest(BaseModel):
    text_feed: str

# --- ENDPOINTS ---

@router.post("/analyze-feed", summary="Analyze video feed", response_model=ThreatAssessment)
async def analyze_feed(request: AnalyzeRequest):
    """
    VAYU Vision Agent: Analyzes live CCTV/Drone footage for logistics threats.
    """
    if not request.video_uris:
        raise HTTPException(status_code=400, detail="No video URIs provided.")

    # Grab the first camera feed from the list
    video_uri = request.video_uris[0] 

    if not video_uri.startswith("gs://"):
        raise HTTPException(status_code=400, detail="Video URI must be a valid Google Cloud Storage URI (gs://...)")

    print(f"🎥 VAYU Vision Agent activated. Analyzing feed: {video_uri}")

    try:
        # Load the lightning-fast Flash model
        model = GenerativeModel("gemini-2.5-flash")

        # Point Vertex AI directly to the video in your Cloud Storage bucket
        video_part = Part.from_uri(uri=video_uri, mime_type="video/mp4")

        # The System Prompt for the AI
        prompt = """
        You are VAYU, an advanced AI Logistics & Traffic Security Commander.
        Analyze this highway/traffic camera video feed.
        Look for any of the following threats:
        1. Accidents / Vehicle Crashes
        2. Protests / Roadblocks / Mobs
        3. Severe Traffic Jams or Flooding
        4. Infrastructure Damage

        Respond ONLY with a valid JSON object using this exact format:
        {
            "threatDetected": true/false,
            "threatType": "Short description of the threat",
            "confidenceScore": 0.0 to 1.0,
            "recommendedAction": "What the fleet should do",
            "severity": "Low/Medium/High/Critical"
        }
        """

        # FORCE Gemini to only return pure JSON (No markdown backticks!)
        generation_config = GenerationConfig(
            response_mime_type="application/json",
            temperature=0.1 # Keep it strictly analytical, zero hallucinations
        )

        # Fire the video and prompt to the cloud
        response = model.generate_content(
            [video_part, prompt],
            generation_config=generation_config
        )

        # Parse the JSON response
        result_dict = json.loads(response.text)
        print(f"✅ Vision Analysis Complete: {result_dict}")

        # Pass it through our Pydantic guard to ensure perfect casing for Flutter
        return ThreatAssessment(**result_dict)

    except Exception as e:
        print(f"❌ VAYU Vision Error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze video: {str(e)}")


@router.post("/analyze-text", summary="Analyze text feed", response_model=ThreatAssessment)
async def analyze_text(request: TextAnalyzeRequest):
    """
    VAYU Text Agent: Analyzes live OSINT data.
    """
    print(f"📝 Analyzing Headline: {request.text_feed}")
    
    try:
        model = GenerativeModel("gemini-2.5-flash")
        
        # The ultimate, zero-tolerance strict JSON prompt
        # The upgraded, dynamic geolocation prompt
        prompt = f"""
        You are VAYU, a logistics security AI and expert geolocator. 
        Analyze this news headline for Indian highway/logistics threats:
        
        HEADLINE: "{request.text_feed}"
        
        Identify the specific highway, city, or region mentioned in the headline. 
        Then, estimate the real-world Latitude and Longitude coordinates for that location.
        
        You MUST respond ONLY with a valid JSON object matching exactly this structure:
        {{
            "threatDetected": true or false,
            "threatType": "String describing the threat (e.g. Accident, Protest, or None)",
            "confidenceScore": 0.9,
            "recommendedAction": "String detailing what fleet commanders should do",
            "severity": "Low, Medium, High, or Critical",
            "latitude": Float representing the estimated latitude,
            "longitude": Float representing the estimated longitude
        }}
        """
        
        # Force JSON mode and set temperature to 0.0 (Zero creativity/hallucination)
        generation_config = GenerationConfig(
            response_mime_type="application/json",
            temperature=0.0 
        )
        
        response = model.generate_content(
            prompt,
            generation_config=generation_config
        )
        
        # Parse the JSON response
        result_dict = json.loads(response.text)
        print(f"🧠 AI Raw Output: {result_dict}")
        
        # 🔥 Push using your dedicated Firebase service file!
        await push_threat_alert(result_dict)
        
        return ThreatAssessment(**result_dict)
        
    except Exception as e:
        print(f"❌ Text Analysis Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))