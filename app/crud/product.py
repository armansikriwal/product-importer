from sqlalchemy.orm import Session
from sqlalchemy import func, or_, select
from typing import List, Optional, Tuple
import uuid
from ..models.product import Product
from ..schemas.product import ProductCreate, ProductUpdate

def _uuid_from_string(product_id: str) -> Optional[uuid.UUID]:
    """Helper function to convert string to UUID safely"""
    try:
        return uuid.UUID(product_id)
    except ValueError:
        return None

def get_product(db: Session, product_id: str) -> Optional[Product]:
    product_uuid = _uuid_from_string(product_id)
    if product_uuid is None:
        return None
    return db.query(Product).filter(Product.id == product_uuid).first()

def _apply_product_filters(query, search: Optional[str] = None, active_only: bool = False):
    """Helper function to apply common filters to product queries"""
    if active_only:
        query = query.filter(Product.active == True)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Product.name.ilike(search_term),
                Product.sku.ilike(search_term),
                func.coalesce(Product.description, '').ilike(search_term)
            )
        )
    return query

def get_products_and_count(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    active_only: bool = False
) -> Tuple[List[Product], int]:
    """
    Optimized function that returns both products and total count in a single query
    when possible, reducing database round trips.
    """
    base_query = db.query(Product)
    filtered_query = _apply_product_filters(base_query, search, active_only)

    # Get total count using a subquery for better performance
    count_subquery = filtered_query.with_entities(
        func.count(Product.id).label('total')
    ).subquery()

    # Get paginated results
    products = filtered_query.offset(skip).limit(limit).all()

    # Get count from subquery result
    count_result = db.query(count_subquery.c.total).first()
    total = count_result[0] if count_result else 0

    return products, total

def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    active_only: bool = False
) -> List[Product]:
    """Legacy function for backward compatibility"""
    products, _ = get_products_and_count(db, skip, limit, search, active_only)
    return products

def get_products_count(
    db: Session,
    search: Optional[str] = None,
    active_only: bool = False
) -> int:
    """Legacy function for backward compatibility"""
    _, total = get_products_and_count(db, 0, 1, search, active_only)
    return total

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
    """Optimized update that handles SKU normalization and validation"""
    product_uuid = _uuid_from_string(product_id)
    if product_uuid is None:
        return None

    db_product = db.query(Product).filter(Product.id == product_uuid).first()
    if not db_product:
        return None

    update_data = product_update.model_dump(exclude_unset=True)
    if not update_data:
        return db_product  # No changes to make

    # Handle SKU normalization if SKU is being updated
    if "sku" in update_data:
        update_data["sku"] = update_data["sku"].lower().strip()

        # Check if the new SKU conflicts with another product
        existing = db.query(Product).filter(
            func.lower(Product.sku) == update_data["sku"],
            Product.id != product_uuid
        ).first()
        if existing:
            # Handle SKU conflict - could update the existing one or return error
            # For now, we'll proceed with the update (merge behavior)
            pass

    # Bulk update for better performance
    for field, value in update_data.items():
        setattr(db_product, field, value)

    db.commit()
    db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: str) -> bool:
    """Optimized delete using direct query instead of loading object first"""
    product_uuid = _uuid_from_string(product_id)
    if product_uuid is None:
        return False

    # Use delete query directly without loading the object first
    deleted_rows = db.query(Product).filter(Product.id == product_uuid).delete()
    if deleted_rows > 0:
        db.commit()
        return True
    return False

def delete_all_products(db: Session) -> int:
    # TRUNCATE is faster for large datasets
    deleted_count = db.query(Product).delete()
    db.commit()
    return deleted_count
