from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ImportJobBase(BaseModel):
    status: str
    total_rows: Optional[int] = None
    processed_rows: Optional[int] = None
    error_message: Optional[str] = None

class ImportJobCreate(ImportJobBase):
    pass

class ImportJobUpdate(ImportJobBase):
    pass

class ImportJob(ImportJobBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
