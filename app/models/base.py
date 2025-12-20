from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@postgres:5432/product_importer")

# Lazy engine creation to avoid import-time database connections
def get_engine():
    return create_engine(DATABASE_URL)

def get_session_local():
    return sessionmaker(autocommit=False, autoflush=False, bind=get_engine())

# For backward compatibility, create these when first accessed
_engine = None
_session_local = None

def engine():
    global _engine
    if _engine is None:
        _engine = get_engine()
    return _engine

def SessionLocal():
    global _session_local
    if _session_local is None:
        _session_local = get_session_local()
    return _session_local

Base = declarative_base()
