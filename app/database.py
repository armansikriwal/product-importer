from sqlalchemy.orm import Session
from .models.base import SessionLocal, engine

def get_db() -> Session:
    """
    Dependency that provides database session.
    Sessions are automatically closed after request completion.
    """
    db = SessionLocal()()
    try:
        yield db
    finally:
        db.close()
