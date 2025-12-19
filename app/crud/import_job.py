from sqlalchemy.orm import Session
from ..models import ImportJob, ImportStatus
from ..schemas import ImportJobCreate, ImportJobUpdate
from typing import Optional
import uuid

def get_import_job(db: Session, job_id: str):
    return db.query(ImportJob).filter(ImportJob.id == job_id).first()

def create_import_job(db: Session):
    db_job = ImportJob()
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

def update_import_job_status(
    db: Session,
    job_id: str,
    status: ImportStatus,
    processed_rows: Optional[int] = None,
    total_rows: Optional[int] = None,
    error_message: Optional[str] = None
):
    db_job = get_import_job(db, job_id)
    if db_job:
        db_job.status = status
        if processed_rows is not None:
            db_job.processed_rows = processed_rows
        if total_rows is not None:
            db_job.total_rows = total_rows
        if error_message is not None:
            db_job.error_message = error_message
        db.commit()
        db.refresh(db_job)
    return db_job
