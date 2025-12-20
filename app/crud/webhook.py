from sqlalchemy.orm import Session
from ..models import Webhook
from ..schemas.webhook import WebhookCreate, WebhookUpdate
from typing import Optional, List

def get_webhook(db: Session, webhook_id: str):
    return db.query(Webhook).filter(Webhook.id == webhook_id).first()

def get_webhooks(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    event_type: Optional[str] = None,
    enabled_only: bool = False
):
    query = db.query(Webhook)

    if enabled_only:
        query = query.filter(Webhook.enabled == True)

    if event_type:
        query = query.filter(Webhook.event_type == event_type)

    return query.offset(skip).limit(limit).all()

def get_webhooks_count(
    db: Session,
    event_type: Optional[str] = None,
    enabled_only: bool = False
):
    query = db.query(Webhook)

    if enabled_only:
        query = query.filter(Webhook.enabled == True)

    if event_type:
        query = query.filter(Webhook.event_type == event_type)

    return query.count()

def create_webhook(db: Session, webhook: WebhookCreate):
    # Explicitly convert URL to string to avoid database type issues
    db_webhook = Webhook(
        url=str(webhook.url),
        event_type=webhook.event_type,
        enabled=webhook.enabled
    )
    db.add(db_webhook)
    db.commit()
    db.refresh(db_webhook)
    return db_webhook

def update_webhook(db: Session, webhook_id: str, webhook_update: WebhookUpdate):
    db_webhook = get_webhook(db, webhook_id)
    if db_webhook:
        update_data = webhook_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            # Convert URL to string if it's a URL object
            if key == 'url':
                setattr(db_webhook, key, str(value))
            else:
                setattr(db_webhook, key, value)
        db.commit()
        db.refresh(db_webhook)
    return db_webhook

def delete_webhook(db: Session, webhook_id: str):
    db_webhook = get_webhook(db, webhook_id)
    if db_webhook:
        db.delete(db_webhook)
        db.commit()
        return True
    return False

def get_enabled_webhooks_by_event(db: Session, event_type: str):
    """Get all enabled webhooks for a specific event type."""
    return db.query(Webhook).filter(
        Webhook.event_type == event_type,
        Webhook.enabled == True
    ).all()
