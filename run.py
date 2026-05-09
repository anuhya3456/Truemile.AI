#!/usr/bin/env python3
"""
TrueMile Fleet Optimization System - Entry Point

This script provides a clean entry point for running the application.
The main application logic is in app/main.py
"""
import asyncio
import uvicorn
from app.main import app

if __name__ == "__main__":
    # Configure uvicorn for development
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        access_log=True,
        use_colors=True
    )
