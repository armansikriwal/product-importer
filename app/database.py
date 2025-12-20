from sqlalchemy.orm import Session
from .models.base import SessionLocal, engine

def get_db() -> Session:
    db = SessionLocal()()
    try:
        yield db
    finally:
        db.close()
