from sqlalchemy import Column, Integer, Text, DateTime, Enum, func, String
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum
from .base import Base

class ImportStatus(enum.Enum):
    pending = "pending"
    parsing = "parsing"
    importing = "importing"
    completed = "completed"
    failed = "failed"

class ImportJob(Base):
    __tablename__ = "import_jobs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    status = Column(Enum(ImportStatus), nullable=False, default=ImportStatus.pending)
    total_rows = Column(Integer)
    processed_rows = Column(Integer, default=0)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
