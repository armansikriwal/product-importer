from fastapi import FastAPI
from .routers import upload, jobs, products, webhooks

app = FastAPI(title="Product Importer")

# Include routers
app.include_router(upload.router, prefix="/api/v1", tags=["upload"])
app.include_router(jobs.router, prefix="/api/v1", tags=["jobs"])
app.include_router(products.router, prefix="/api/v1", tags=["products"])
app.include_router(webhooks.router, prefix="/api/v1", tags=["webhooks"])

@app.get("/")
async def root():
    return {"message": "Product Importer API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
