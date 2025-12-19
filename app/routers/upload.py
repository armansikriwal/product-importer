from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..crud import import_job as import_job_crud
from ..models import ImportStatus
from ..workers.tasks import process_csv_import
import aiofiles
import os
import uuid
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def run_csv_import_async(job_id: str, file_path: str):
    """Run CSV import in a thread pool executor."""
    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor() as executor:
        await loop.run_in_executor(executor, process_csv_import, job_id, file_path)

@router.post("/csv")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a CSV file for product import.
    Returns a job ID that can be used to track progress.
    """
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    # Validate file size (50MB limit)
    file_size = 0
    content = await file.read()
    file_size = len(content)

    if file_size > 50 * 1024 * 1024:  # 50MB
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 50MB")

    # Create import job
    db_job = import_job_crud.create_import_job(db)

    # Save file to disk
    file_path = os.path.join(UPLOAD_DIR, f"{db_job.id}.csv")
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(content)

    # Start processing in background (don't wait for completion)
    try:
        loop = asyncio.get_running_loop()
        # Run in background without waiting
        loop.create_task(run_csv_import_async(str(db_job.id), file_path))
    except Exception as e:
        # If starting processing fails, mark job as failed
        import_job_crud.update_import_job_status(
            db, str(db_job.id), ImportStatus.failed, error_message=str(e)
        )
        raise HTTPException(status_code=500, detail=f"Failed to start import: {str(e)}")

    return {"job_id": str(db_job.id), "message": "CSV upload accepted. Import processing started."}
