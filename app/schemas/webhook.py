from pydantic import BaseModel, HttpUrl, field_validator
from typing import Optional
from datetime import datetime
from uuid import UUID

class WebhookBase(BaseModel):
    url: HttpUrl
    event_type: str
    enabled: bool = True

class WebhookCreate(WebhookBase):
    pass

class WebhookUpdate(BaseModel):
    url: Optional[HttpUrl] = None
    event_type: Optional[str] = None
    enabled: Optional[bool] = None

class Webhook(WebhookBase):
    id: str
    created_at: datetime

    @field_validator('id', mode='before')
    @classmethod
    def validate_id(cls, v):
        """Convert UUID to string during validation"""
        if isinstance(v, UUID):
            return str(v)
        return v

    class Config:
        from_attributes = True

class WebhookResponse(BaseModel):
    id: str
    url: str
    event_type: str
    enabled: bool
    created_at: str

class WebhookList(BaseModel):
    items: list[Webhook]
    total: int
    page: int
    page_size: int
    total_pages: int
