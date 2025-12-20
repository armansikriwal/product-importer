from pydantic import BaseModel, HttpUrl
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

class WebhookList(BaseModel):
    items: list[Webhook]
    total: int
    page: int
    page_size: int
    total_pages: int
