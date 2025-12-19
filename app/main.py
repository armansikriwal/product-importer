from fastapi import FastAPI

app = FastAPI(title="Product Importer")

@app.get("/")
async def root():
    return {"message": "Product Importer API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
