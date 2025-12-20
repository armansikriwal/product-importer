#!/usr/bin/env python3
"""
Run script for the Product Importer API.
"""
import uvicorn
import os

if __name__ == "__main__":
    # Set environment variables for local development
    os.environ.setdefault("DATABASE_URL", "sqlite:///./product_importer.db")
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
