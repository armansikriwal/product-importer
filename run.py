#!/usr/bin/env python3
"""
Run script for the Product Importer API.
"""
import uvicorn
import os

if __name__ == "__main__":
    # Get port from environment, default to 8000
    port = int(os.environ.get("PORT", 8000))

    # Set defaults for local development only if not in production
    environment = os.environ.get("ENVIRONMENT", "development")

    if environment != "production":
        # Set environment variables for local development
        os.environ.setdefault("DATABASE_URL", "sqlite:///./product_importer.db")
        os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

    # Production vs development configuration
    if environment == "production":
        # Production settings: no reload, structured logging
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=port,
            reload=False,
            log_level="warning",
            access_log=True,
            workers=1  # Let the platform handle scaling
        )
    else:
        # Development settings: with reload for hot reloading
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=port,
            reload=True,
            log_level="info"
        )
