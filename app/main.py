from fastapi import FastAPI
from .routers import upload, jobs

app = FastAPI(title="Product Importer")

# Include routers
app.include_router(upload.router, prefix="/api/v1", tags=["upload"])
app.include_router(jobs.router, prefix="/api/v1", tags=["jobs"])

@app.get("/")
async def root():
    return {"message": "Product Importer API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
