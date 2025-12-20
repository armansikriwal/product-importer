from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db, SessionLocal
from ..crud import webhook as webhook_crud
from ..schemas.webhook import WebhookCreate, WebhookUpdate, Webhook, WebhookList, WebhookResponse
import httpx
import json
import logging
import requests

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

async def trigger_webhooks_background_async(event_type: str, payload: dict):
    """
    Trigger webhooks for an event asynchronously.
    More efficient than the sync version, better for production use.
    """
    from ..database import SessionLocal

    db = SessionLocal()()
    try:
        webhooks = webhook_crud.get_enabled_webhooks_by_event(db, event_type)
        logger.info(f"Triggering {len(webhooks)} webhooks for event: {event_type}")

        if not webhooks:
            return

        # Create tasks for concurrent webhook triggering
        tasks = []
        for webhook in webhooks:
            task = trigger_webhook(str(webhook.url), payload)
            tasks.append(task)

        # Wait for all webhooks to complete (with timeout)
        try:
            results = await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=30.0)
            success_count = sum(1 for r in results if not isinstance(r, Exception))
            logger.info(f"Successfully triggered {success_count}/{len(webhooks)} webhooks for event: {event_type}")

            # Log failures
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Webhook {webhooks[i].id} failed: {result}")

        except asyncio.TimeoutError:
            logger.warning(f"Webhook triggering timed out after 30 seconds for event: {event_type}")

    except Exception as e:
        logger.error(f"Error triggering webhooks for event {event_type}: {e}")
    finally:
        db.close()

def trigger_webhooks_background(event_type: str, payload: dict):
    """
    Synchronous webhook triggering for background processing.
    """
    db = SessionLocal()()
    try:
        webhooks = webhook_crud.get_enabled_webhooks_by_event(db, event_type)
        logger.info(f"Triggering {len(webhooks)} webhooks for event: {event_type}")

        if not webhooks:
            return

        # Trigger webhooks synchronously
        import requests
        for webhook in webhooks:
            try:
                response = requests.post(
                    str(webhook.url),
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                logger.info(f"Webhook sent to {webhook.url}: {response.status_code}")
            except Exception as e:
                logger.error(f"Failed to send webhook to {webhook.url}: {e}")

    except Exception as e:
        logger.error(f"Error triggering webhooks for event {event_type}: {e}")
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
