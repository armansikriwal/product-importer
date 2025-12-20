from sqlalchemy import Column, String, Text, Numeric, Boolean, DateTime, Index, func
from sqlalchemy.dialects.postgresql import UUID
import uuid
from .base import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    sku = Column(String, nullable=False)
    name = Column(String, nullable=False, index=True)
    description = Column(Text)
    price = Column(Numeric(10, 2))
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Unique index on lower(sku)
    __table_args__ = (
        Index('idx_products_sku_lower', func.lower(sku), unique=True),
        Index('idx_products_sku_name_active', sku, name, active),
    )
