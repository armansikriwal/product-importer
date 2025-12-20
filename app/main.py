from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os
import logging

from .routers import products, upload, jobs, webhooks
from .database import engine
from .models.base import Base

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events."""
    # Startup
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine())
        logger.info("Database tables created successfully!")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        # Don't fail the startup if table creation fails
        # This allows the app to start even if tables already exist

    yield

    # Shutdown (if needed)
    pass

app = FastAPI(title="Product Importer API", version="1.0.0", lifespan=lifespan)

# Mount static files (only for specific paths to avoid conflicting with API routes)
static_path = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.exists(static_path):
    # Serve index.html at root
    @app.get("/", response_class=FileResponse)
    async def read_index():
        return FileResponse(os.path.join(static_path, "index.html"), media_type="text/html")

    # Mount static directory for other assets
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers (order matters for path matching)
app.include_router(products.router, prefix="/api/v1", tags=["products"])
app.include_router(jobs.router, prefix="/api/v1", tags=["jobs"])
app.include_router(upload.router, prefix="/api/v1", tags=["upload"])
app.include_router(webhooks.router, prefix="/api/v1", tags=["webhooks"])

@app.get("/api")
async def api_root():
    return {"message": "Product Importer API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
