"""
User Service for Umbra Educational Data Platform.

This service handles all user-related operations including:
- User registration and authentication
- Profile management
- User preferences and settings
"""

__version__ = "1.0.0"

from fastapi import FastAPI

app = FastAPI(
    title="User Service",
    description="Handles user authentication, profile management, and more.",
    version=__version__,
)

@app.get("/health", tags=["Health"])
async def health_check():
    """Check the health of the service."""
    return {"status": "ok", "service": "User Service"}