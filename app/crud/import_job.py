from sqlalchemy.orm import Session
from typing import Optional
import uuid
from ..models.import_job import ImportJob, ImportStatus
from ..schemas.import_job import ImportJobCreate

def get_import_job(db: Session, job_id: str) -> Optional[ImportJob]:
    try:
        job_uuid = uuid.UUID(job_id)
        return db.query(ImportJob).filter(ImportJob.id == job_uuid).first()
    except ValueError:
        return None

def create_import_job(db: Session) -> ImportJob:
    db_job = ImportJob(status=ImportStatus.pending)
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

def update_import_job_status(
    db: Session,
    job_id: str,
    status: ImportStatus,
    total_rows: Optional[int] = None,
    processed_rows: Optional[int] = None,
    error_message: Optional[str] = None
) -> Optional[ImportJob]:
    try:
        job_uuid = uuid.UUID(job_id)
        db_job = db.query(ImportJob).filter(ImportJob.id == job_uuid).first()
        if db_job:
            db_job.status = status
            if total_rows is not None:
                db_job.total_rows = total_rows
            if processed_rows is not None:
                db_job.processed_rows = processed_rows
            if error_message is not None:
                db_job.error_message = error_message
            db.commit()
            db.refresh(db_job)
        return db_job
    except ValueError:
        return None

def increment_processed_rows(db: Session, job_id: str, increment: int = 1) -> Optional[ImportJob]:
    try:
        job_uuid = uuid.UUID(job_id)
        db_job = db.query(ImportJob).filter(ImportJob.id == job_uuid).first()
        if db_job:
            db_job.processed_rows += increment
            db.commit()
            db.refresh(db_job)
        return db_job
    except ValueError:
        return None
