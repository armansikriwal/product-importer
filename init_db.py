#!/usr/bin/env python3
"""
Database initialization script for Docker.
"""
import time
import os
import sys
sys.path.append('.')

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from app.models.base import Base
from app.workers.celery_app import celery_app

def wait_for_db(engine, max_retries=30, delay=2):
    """Wait for database to be ready."""
    for i in range(max_retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("Database is ready!")
            return True
        except OperationalError:
            print(f"Database not ready, retrying in {delay} seconds... ({i+1}/{max_retries})")
            time.sleep(delay)
    return False

def init_database():
    """Initialize database and run migrations."""
    database_url = os.getenv("DATABASE_URL", "postgresql://user:password@postgres:5432/product_importer")

    print(f"Initializing database with URL: {database_url}")

    # Create engine
    engine = create_engine(database_url)

    # Wait for database to be ready
    if not wait_for_db(engine):
        print("Failed to connect to database")
        sys.exit(1)

    try:
        # Create all tables
        print("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully!")

    except Exception as e:
        print(f"Error creating tables: {e}")
        sys.exit(1)

if __name__ == "__main__":
    init_database()
