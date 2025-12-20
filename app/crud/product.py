from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from ..models import Product
from ..schemas.product import ProductCreate, ProductUpdate
from typing import Optional, List

def get_product(db: Session, product_id: str):
    return db.query(Product).filter(Product.id == product_id).first()

def get_product_by_sku(db: Session, sku: str):
    return db.query(Product).filter(func.lower(Product.sku) == sku.lower()).first()

def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    active_only: bool = False
):
    query = db.query(Product)

    if active_only:
        query = query.filter(Product.active == True)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                Product.name.ilike(search_filter),
                Product.sku.ilike(search_filter),
                Product.description.ilike(search_filter)
            )
        )

    return query.offset(skip).limit(limit).all()

def get_products_count(
    db: Session,
    search: Optional[str] = None,
    active_only: bool = False
):
    query = db.query(func.count(Product.id))

    if active_only:
        query = query.filter(Product.active == True)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                Product.name.ilike(search_filter),
                Product.sku.ilike(search_filter),
                Product.description.ilike(search_filter)
            )
        )

    return query.scalar()

def create_product(db: Session, product: ProductCreate):
    # Check if product with same SKU exists (case-insensitive)
    existing = get_product_by_sku(db, product.sku)
    if existing:
        # Update existing product
        for key, value in product.model_dump().items():
            setattr(existing, key, value)
        db.commit()
        db.refresh(existing)
        return existing

    # Create new product
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: str, product_update: ProductUpdate):
    db_product = get_product(db, product_id)
    if db_product:
        update_data = product_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_product, key, value)
        db.commit()
        db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: str):
    db_product = get_product(db, product_id)
    if db_product:
        db.delete(db_product)
        db.commit()
        return True
    return False

def delete_all_products(db: Session):
    deleted_count = db.query(Product).delete()
    db.commit()
    return deleted_count
