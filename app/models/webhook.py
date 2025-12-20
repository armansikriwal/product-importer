from sqlalchemy import Column, String, Boolean, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
import uuid
from .base import Base

class Webhook(Base):
    __tablename__ = "webhooks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    url = Column(String, nullable=False)
    event_type = Column(String, nullable=False)  # e.g., "product.created", "import.completed"
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    @property
    def id_str(self) -> str:
        """Return id as string for Pydantic serialization"""
        return str(self.id)

    def __init__(self, **kwargs):
        # Ensure URL is always a string for database storage
        if 'url' in kwargs:
            kwargs['url'] = str(kwargs['url'])
        super().__init__(**kwargs)
