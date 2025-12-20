from pydantic import BaseModel, HttpUrl, field_serializer, model_serializer
from typing import Optional
from datetime import datetime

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

    class Config:
        from_attributes = True
        # Map SQLAlchemy id field to Pydantic id field using id_str property
        @staticmethod
        def model_rebuild():
            Webhook.model_fields['id'].alias = 'id_str'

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
