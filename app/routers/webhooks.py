from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..crud import webhook as webhook_crud
from ..schemas.webhook import WebhookCreate, WebhookUpdate, Webhook, WebhookList, WebhookResponse
import httpx
import json
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/webhooks", response_model=WebhookList)
async def get_webhooks(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=1000, description="Items per page"),
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    enabled_only: bool = Query(False, description="Only return enabled webhooks")
):
    """
    Get paginated list of webhooks with optional filtering.
    """
    skip = (page - 1) * page_size

    webhooks = webhook_crud.get_webhooks(
        db=db,
        skip=skip,
        limit=page_size,
        event_type=event_type,
        enabled_only=enabled_only
    )

    total = webhook_crud.get_webhooks_count(
        db=db,
        event_type=event_type,
        enabled_only=enabled_only
    )

    total_pages = (total + page_size - 1) // page_size

    return WebhookList(
        items=webhooks,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )

@router.get("/webhooks/{webhook_id}", response_model=Webhook)
async def get_webhook(webhook_id: str, db: Session = Depends(get_db)):
    """
    Get a specific webhook by ID.
    """
    db_webhook = webhook_crud.get_webhook(db, webhook_id=webhook_id)
    if db_webhook is None:
        raise HTTPException(status_code=404, detail="Webhook not found")
    return db_webhook

@router.post("/webhooks")
async def create_webhook(webhook: WebhookCreate, db: Session = Depends(get_db)):
    """
    Create a new webhook.
    """
    # Pass the WebhookCreate object directly - field serializer handles URL conversion
    db_webhook = webhook_crud.create_webhook(db=db, webhook=webhook)
    # Return JSONResponse to bypass all validation
    return JSONResponse(
        status_code=201,
        content={
            "id": str(db_webhook.id),
            "url": db_webhook.url,
            "event_type": db_webhook.event_type,
            "enabled": db_webhook.enabled,
            "created_at": db_webhook.created_at.isoformat()
        }
    )

@router.put("/webhooks/{webhook_id}", response_model=Webhook)
async def update_webhook(
    webhook_id: str,
    webhook_update: WebhookUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing webhook.
    """
    db_webhook = webhook_crud.update_webhook(db, webhook_id=webhook_id, webhook_update=webhook_update)
    if db_webhook is None:
        raise HTTPException(status_code=404, detail="Webhook not found")
    return db_webhook

@router.delete("/webhooks/{webhook_id}")
async def delete_webhook(webhook_id: str, db: Session = Depends(get_db)):
    """
    Delete a webhook by ID.
    """
    success = webhook_crud.delete_webhook(db, webhook_id=webhook_id)
    if not success:
        raise HTTPException(status_code=404, detail="Webhook not found")
    return {"message": "Webhook deleted successfully"}

async def trigger_webhook(url: str, payload: dict):
    """
    Send webhook payload to a single URL.
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            logger.info(f"Webhook sent to {url}: {response.status_code}")
    except Exception as e:
        logger.error(f"Failed to send webhook to {url}: {e}")

def trigger_webhooks_background(event_type: str, payload: dict):
    """
    Trigger webhooks for an event in the background.
    Creates its own database session to avoid session sharing issues.
    """
    from ..database import SessionLocal

    print(f"🎯 WEBHOOK TRIGGER: Background webhook trigger called for event: {event_type}")
    db = SessionLocal()
    try:
        webhooks = webhook_crud.get_enabled_webhooks_by_event(db, event_type)
        print(f"🎯 WEBHOOK TRIGGER: Found {len(webhooks)} enabled webhooks for event: {event_type}")

        for webhook in webhooks:
            print(f"🎯 WEBHOOK TRIGGER: Triggering webhook to {webhook.url} for event {event_type}")
            # In a real implementation, you'd use a task queue like Celery
            # For now, we'll use asyncio.create_task for background processing
            import asyncio
            asyncio.create_task(trigger_webhook(str(webhook.url), payload))
    except Exception as e:
        print(f"🎯 WEBHOOK TRIGGER ERROR: {e}")
    finally:
        db.close()

@router.post("/webhooks/test/{webhook_id}")
async def test_webhook(
    webhook_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Test a webhook by sending a sample payload.
    """
    db_webhook = webhook_crud.get_webhook(db, webhook_id=webhook_id)
    if db_webhook is None:
        raise HTTPException(status_code=404, detail="Webhook not found")

    test_payload = {
        "event": "webhook.test",
        "webhook_id": str(db_webhook.id),
        "timestamp": "2025-12-20T09:07:00Z",
        "data": {
            "message": "This is a test webhook",
            "webhook_url": str(db_webhook.url),
            "event_type": db_webhook.event_type
        }
    }

    background_tasks.add_task(trigger_webhook, str(db_webhook.url), test_payload)

    return {"message": "Test webhook sent", "webhook_id": webhook_id}
