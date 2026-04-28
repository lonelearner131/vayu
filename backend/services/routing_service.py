import os
import logging
import googlemaps
import polyline

logger = logging.getLogger(__name__)

def calculate_smart_detour(threat_lat: float, threat_lng: float) -> dict:
    """
    Calculates a real-world route from Mumbai to Delhi, but actively
    creates a waypoint to detour AROUND the threat coordinates.
    """
    api_key = os.environ.get("GOOGLE_MAPS_API_KEY")
    
    # 🏁 Hardcoded for our Hackathon Demo:
    origin = "Mumbai, Maharashtra, India"
    destination = "Delhi, India"
    
    # We create a "safe waypoint" by pushing the route 30km East of the threat
    safe_waypoint = f"{threat_lat},{threat_lng + 0.3}"

    try:
        if api_key and api_key != "AIzaSyYourKeyHere...":
            # 🟢 USE REAL GOOGLE MAPS DIRECTIONS API
            gmaps = googlemaps.Client(key=api_key)
            directions = gmaps.directions(
                origin,
                destination,
                waypoints=[safe_waypoint],
                mode="driving"
            )
            encoded_poly = directions[0]['overview_polyline']['points']
            decoded_points = polyline.decode(encoded_poly)
        else:
            # 🟡 HACKATHON FALLBACK: If no API key, use a pre-calculated realistic detour curve
            logger.warning("No valid Google Maps API key. Using Demo Detour Route.")
            decoded_points = [
                (19.0760, 72.8777), (19.5, 73.0), (threat_lat, threat_lng + 0.4), 
                (21.0, 74.5), (23.0, 75.5), (25.0, 76.5), (28.6139, 77.2090)
            ]

        # Format the coordinates perfectly for Flutter
        route_payload = {
            "id": "detour_route_001",
            "status": "REROUTED",
            "points": [{"lat": p[0], "lng": p[1]} for p in decoded_points]
        }
        return route_payload
        
    except Exception as e:
        logger.error(f"Routing engine failed: {e}")
        return None