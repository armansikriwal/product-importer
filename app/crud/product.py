from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import List, Optional
import uuid
from ..models.product import Product
from ..schemas.product import ProductCreate, ProductUpdate

def get_product(db: Session, product_id: str) -> Optional[Product]:
    try:
        product_uuid = uuid.UUID(product_id)
        return db.query(Product).filter(Product.id == product_uuid).first()
    except ValueError:
        return None

def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    active_only: bool = False
) -> List[Product]:
    query = db.query(Product)

    if active_only:
        query = query.filter(Product.active == True)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Product.name.ilike(search_term),
                Product.sku.ilike(search_term),
                Product.description.ilike(search_term)
            )
        )

    return query.offset(skip).limit(limit).all()

def get_products_count(
    db: Session,
    search: Optional[str] = None,
    active_only: bool = False
) -> int:
    query = db.query(func.count(Product.id))

    if active_only:
        query = query.filter(Product.active == True)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Product.name.ilike(search_term),
                Product.sku.ilike(search_term),
                Product.description.ilike(search_term)
            )
        )

    return query.scalar()

def create_product(db: Session, product: ProductCreate) -> Product:
    # Normalize SKU to lowercase
    normalized_sku = product.sku.lower().strip()

    # Check if product with this SKU already exists
    existing = db.query(Product).filter(func.lower(Product.sku) == normalized_sku).first()
    if existing:
        # Update existing product
        for field, value in product.model_dump().items():
            if field == "sku":
                setattr(existing, field, normalized_sku)
            else:
                setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return existing
    else:
        # Create new product
        product_data = product.model_dump()
        product_data["sku"] = normalized_sku
        db_product = Product(**product_data)
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product

def update_product(db: Session, product_id: str, product_update: ProductUpdate) -> Optional[Product]:
    try:
        product_uuid = uuid.UUID(product_id)
        db_product = db.query(Product).filter(Product.id == product_uuid).first()
        if db_product:
            update_data = product_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_product, field, value)
            db.commit()
            db.refresh(db_product)
        return db_product
    except ValueError:
        return None

def delete_product(db: Session, product_id: str) -> bool:
    try:
        product_uuid = uuid.UUID(product_id)
        db_product = db.query(Product).filter(Product.id == product_uuid).first()
        if db_product:
            db.delete(db_product)
            db.commit()
            return True
        return False
    except ValueError:
        return False

def delete_all_products(db: Session) -> int:
    # TRUNCATE is faster for large datasets
    deleted_count = db.query(Product).delete()
    db.commit()
    return deleted_count
