from pydantic import BaseModel, Field, field_serializer
from typing import Optional
from datetime import datetime
from uuid import UUID

class ProductBase(BaseModel):
    sku: str = Field(..., description="Product SKU (Stock Keeping Unit)")
    name: str = Field(..., description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    price: Optional[float] = Field(None, description="Product price")
    active: bool = Field(True, description="Whether the product is active")

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    price: Optional[float] = Field(None, description="Product price")
    active: Optional[bool] = Field(None, description="Whether the product is active")

class Product(ProductBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

    @field_serializer('id')
    def serialize_id(self, value: UUID) -> str:
        return str(value)

class ProductList(BaseModel):
    items: list[Product]
    total: int
    page: int
    page_size: int
    total_pages: int
