from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
import asyncio
from ..database import get_db
from ..crud import product as product_crud
from ..schemas.product import ProductCreate, ProductUpdate, Product, ProductList

router = APIRouter()

@router.get("/products", response_model=ProductList)
async def get_products(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=1000, description="Items per page"),
    search: Optional[str] = Query(None, description="Search term"),
    active_only: bool = Query(False, description="Only return active products")
):
    """
    Get paginated list of products with optional search and filtering.
    Optimized to reduce database round trips.
    """
    skip = (page - 1) * page_size

    # Use optimized function that gets both data and count in one go
    products, total = product_crud.get_products_and_count(
        db=db,
        skip=skip,
        limit=page_size,
        search=search,
        active_only=active_only
    )

    total_pages = (total + page_size - 1) // page_size  # Ceiling division

    return ProductList(
        items=products,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )

@router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str, db: Session = Depends(get_db)):
    """
    Get a specific product by ID.
    """
    db_product = product_crud.get_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

@router.post("/products", response_model=Product, status_code=201)
async def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """
    Create a new product. If a product with the same SKU exists, it will be updated.
    Triggers webhooks for product.created events asynchronously.
    """
    db_product = product_crud.create_product(db=db, product=product)

    # Trigger webhooks for product creation asynchronously
    webhook_payload = {
        "event": "product.created",
        "product_id": str(db_product.id),
        "sku": db_product.sku,
        "name": db_product.name,
        "timestamp": db_product.created_at.isoformat()
    }

    # Trigger webhooks synchronously in background thread
    from .webhooks import trigger_webhooks_background
    import threading

    def trigger_webhooks():
        trigger_webhooks_background("product.created", webhook_payload)

    thread = threading.Thread(target=trigger_webhooks, daemon=True)
    thread.start()

    return db_product

@router.put("/products/{product_id}", response_model=Product)
async def update_product(
    product_id: str,
    product_update: ProductUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing product.
    """
    db_product = product_crud.update_product(db, product_id=product_id, product_update=product_update)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

@router.delete("/products/{product_id}")
async def delete_product(product_id: str, db: Session = Depends(get_db)):
    """
    Delete a product by ID.
    """
    success = product_crud.delete_product(db, product_id=product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

@router.delete("/products")
async def delete_all_products(db: Session = Depends(get_db)):
    """
    Delete all products. Use with caution!
    """
    deleted_count = product_crud.delete_all_products(db)
    return {"message": f"Deleted {deleted_count} products successfully"}
