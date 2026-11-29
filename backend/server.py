"""Compatibility entry point. The project now uses FastAPI, not the old Flask echo server."""
from backend.api import app

__all__ = ["app"]
