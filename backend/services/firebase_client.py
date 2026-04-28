import os
import logging
import asyncio
import firebase_admin
from firebase_admin import credentials, db

logger = logging.getLogger(__name__)

def initialize_firebase():
    """Initializes the Firebase Admin SDK using credentials from environment."""
    if firebase_admin._apps:
        return

    cred_path = os.environ.get("FIREBASE_CREDENTIALS")
    if not cred_path:
        logger.warning("FIREBASE_CREDENTIALS not set. Skipping Firebase initialization.")
        return

    if not os.path.exists(cred_path):
        logger.warning(f"Firebase credentials not found at {cred_path}. Skipping initialization.")
        return

    try:
        # Note: Depending on the Firebase Realtime Database setup, you may need to 
        # supply databaseURL to options if the service account doesn't implicitly bind it.
        # e.g., firebase_admin.initialize_app(cred, {'databaseURL': 'https://<PROJECT-ID>.firebaseio.com'})
        # We will pass databaseURL if FIREBASE_DATABASE_URL is set.
        cred = credentials.Certificate(cred_path)
        
        options = {}
        db_url = os.environ.get("FIREBASE_DATABASE_URL")
        if db_url:
            options["databaseURL"] = db_url
            
        firebase_admin.initialize_app(cred, options=options if options else None)
        logger.info("Firebase initialized successfully.")
    except Exception as e:
        logger.exception(f"Error initializing Firebase with credentials at {cred_path}: {e}")

# Call initialization on load
initialize_firebase()

async def push_threat_alert(payload: dict) -> bool:
    """Writes the given payload to the /active_threats node in Firebase Realtime Database.
    
    Args:
        payload (dict): The threat assessment payload to push.
        
    Returns:
        bool: True if push was successful, False otherwise.
    """
    if not firebase_admin._apps:
        logger.warning("Firebase app is not initialized. Cannot push threat alert.")
        return False

    try:
        # Pushing to Firebase DB creates a new child node with a unique generated key.
        # Running via asyncio.to_thread to prevent blocking the async event loop 
        # (though firebase python sdk db ops are typically blocking network calls).
        ref = db.reference('/active_threats')
        
        def _push():
            new_ref = ref.push()
            new_ref.set(payload)
            return new_ref.key
            
        key = await asyncio.to_thread(_push)
        logger.info(f"Threat alert pushed to Firebase successfully with key: {key}")
        return True
    except Exception as e:
        logger.exception(f"Error pushing threat alert to Firebase: {e}")
        return False

async def push_route_update(payload: dict) -> bool:
    """Writes the given route payload to the /active_routes node in Firebase Realtime Database.
    
    Args:
        payload (dict): The route update payload to push.
        
    Returns:
        bool: True if push was successful, False otherwise.
    """
    if not firebase_admin._apps:
        logger.warning("Firebase app is not initialized. Cannot push route update.")
        return False

    try:
        ref = db.reference('/active_routes')
        
        def _push():
            new_ref = ref.push()
            new_ref.set(payload)
            return new_ref.key
            
        key = await asyncio.to_thread(_push)
        logger.info(f"Route update pushed to Firebase successfully with key: {key}")
        return True
    except Exception as e:
        logger.exception(f"Error pushing route update to Firebase: {e}")
        return False
