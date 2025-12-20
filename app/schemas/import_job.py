from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models import ImportStatus

class ImportJobBase(BaseModel):
    status: ImportStatus
    total_rows: Optional[int] = None
    processed_rows: int = 0
    error_message: Optional[str] = None

class ImportJob(ImportJobBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ImportJobCreate(BaseModel):
    pass  # Will be created automatically

class ImportProgress(BaseModel):
    status: str
    processed_rows: int
    total_rows: Optional[int] = None
    percentage: Optional[float] = None
    message: Optional[str] = None
