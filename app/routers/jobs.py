from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..crud import import_job as import_job_crud
from ..models import ImportStatus
import asyncio
import json

router = APIRouter()

@router.get("/jobs/{job_id}/events")
async def job_progress_events(job_id: str):
    """
    Server-Sent Events endpoint for real-time job progress updates.
    """
    async def event_generator():
        from ..database import SessionLocal

        while True:
            # Create a fresh database session for each poll to ensure we get latest data
            db = SessionLocal()()
            try:
                db_job = import_job_crud.get_import_job(db, job_id)
                if not db_job:
                    yield f"data: {json.dumps({'error': 'Job not found'})}\n\n"
                    break

                # Calculate progress percentage
                percentage = None
                if db_job.total_rows and db_job.total_rows > 0:
                    percentage = (db_job.processed_rows / db_job.total_rows) * 100

                progress_data = {
                    "status": db_job.status.value,
                    "processed_rows": db_job.processed_rows,
                    "total_rows": db_job.total_rows,
                    "percentage": round(percentage, 2) if percentage is not None else None,
                    "message": None
                }

                # Add error message if failed
                if db_job.status == ImportStatus.failed:
                    progress_data["message"] = db_job.error_message or "Import failed"

                yield f"data: {json.dumps(progress_data)}\n\n"

                # Stop streaming if job is completed or failed
                if db_job.status in [ImportStatus.completed, ImportStatus.failed]:
                    break

                # Wait before next update - optimized for large files
                if db_job.status == ImportStatus.importing:
                    # Adaptive polling based on file size
                    if db_job.total_rows and db_job.total_rows > 100000:  # Large files (>100k rows)
                        await asyncio.sleep(1.0)  # 1s for very large files
                    else:
                        await asyncio.sleep(0.5)  # 500ms for smaller files
                elif db_job.status == ImportStatus.parsing:
                    await asyncio.sleep(0.2)  # 200ms during parsing
                else:
                    await asyncio.sleep(1)   # 1s for other states
            finally:
                db.close()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Cache-Control",
        }
    )

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """
    Get the current status of an import job.
    """
    db_job = import_job_crud.get_import_job(db, job_id)
    if not db_job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Calculate progress percentage
    percentage = None
    if db_job.total_rows and db_job.total_rows > 0:
        percentage = (db_job.processed_rows / db_job.total_rows) * 100

    return {
        "id": db_job.id,
        "status": db_job.status.value,
        "processed_rows": db_job.processed_rows,
        "total_rows": db_job.total_rows,
        "percentage": round(percentage, 2) if percentage is not None else None,
        "error_message": db_job.error_message,
        "created_at": db_job.created_at,
        "updated_at": db_job.updated_at
    }
