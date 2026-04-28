import os
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import analyze, vision, osint, dispatcher


def get_application() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        FastAPI: Configured FastAPI instance with routers included.
    """
    app = FastAPI(
        title="VAYU Logistics API",
        version="0.1.0",
        description="Backend service for the VAYU AI logistics platform.",
    )

    # Configure CORS for Flutter frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    app.include_router(analyze.router, prefix="/api/v1", tags=["analyze"])
    app.include_router(vision.router, prefix="/api/v1", tags=["vision"])
    app.include_router(osint.router, prefix="/api/v1", tags=["osint"])
    app.include_router(dispatcher.router, prefix="/api/v1", tags=["dispatcher"])
    return app


app: FastAPI = get_application()
