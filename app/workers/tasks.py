from .celery_app import celery_app
from ..models.base import SessionLocal
from ..models import ImportStatus, Product
from ..crud import import_job as import_job_crud, product as product_crud
from ..schemas.product import ProductCreate
import pandas as pd
import os
import logging
import time

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def process_csv_import(self, job_id: str, file_path: str):
    """
    Process CSV import asynchronously.
    Multiple imports can run concurrently.
    """
    logger.info(f"Starting import job {job_id} for file {file_path}")
    db = SessionLocal()()
    try:
        # Update status to parsing
        logger.info(f"Job {job_id}: Setting status to parsing")
        import_job_crud.update_import_job_status(db, job_id, ImportStatus.parsing)

        # Read and count rows
        logger.info(f"Job {job_id}: Reading CSV file {file_path}")
        df = pd.read_csv(file_path)
        total_rows = len(df)
        logger.info(f"Job {job_id}: CSV has {total_rows} rows")

        # Update total rows
        import_job_crud.update_import_job_status(
            db, job_id, ImportStatus.parsing, total_rows=total_rows
        )

        # Update status to importing
        import_job_crud.update_import_job_status(db, job_id, ImportStatus.importing)

        # Process in optimized batches for maximum speed
        batch_size = 1000  # Larger batches for better performance
        processed_count = 0

        for i in range(0, total_rows, batch_size):
            batch_df = df.iloc[i:i+batch_size]
            batch_products = []

            # Prepare batch data
            for _, row in batch_df.iterrows():
                try:
                    # Extract product data
                    product_data = {
                        "sku": str(row.get("sku", "")).strip(),
                        "name": str(row.get("name", "")).strip(),
                        "description": str(row.get("description", "")) if pd.notna(row.get("description")) else None,
                        "price": float(row.get("price")) if pd.notna(row.get("price")) else None,
                        "active": bool(row.get("active", True))
                    }

                    # Skip rows with empty SKU
                    if not product_data["sku"]:
                        processed_count += 1
                        continue

                    # Normalize SKU to lowercase for consistency
                    product_data["sku"] = product_data["sku"].lower()

                    batch_products.append(product_data)

                except Exception as e:
                    logger.error(f"Error preparing row {processed_count + 1}: {e}")
                    processed_count += 1
                    continue

            # Bulk upsert batch for maximum performance
            if batch_products:
                try:
                    from sqlalchemy import text
                    from datetime import datetime

                    # Use SQLAlchemy bulk operations for better performance and reliability
                    # First try bulk insert, then handle conflicts
                    for product_data in batch_products:
                        try:
                            # Check if product exists
                            existing = db.query(Product).filter_by(sku=product_data["sku"]).first()
                            if existing:
                                # Update existing
                                for key, value in product_data.items():
                                    if key != 'sku':  # Don't update SKU
                                        setattr(existing, key, value)
                                existing.updated_at = datetime.utcnow()
                            else:
                                # Create new with timestamps
                                product_data['created_at'] = datetime.utcnow()
                                product_data['updated_at'] = datetime.utcnow()
                                db_product = Product(**product_data)
                                db.add(db_product)

                            # Commit in smaller batches to avoid memory issues and reduce lock time
                            if len(db.new) + len(db.dirty) >= 50:  # Smaller batches
                                db.commit()
                                # Small delay to reduce database contention
                                time.sleep(0.01)

                        except Exception as e2:
                            logger.error(f"Error processing product {product_data.get('sku', 'unknown')}: {e2}")
                            continue

                    # Final commit for remaining items
                    db.commit()

                except Exception as e:
                    logger.error(f"Error in batch processing: {e}")
                    db.rollback()
                    # Fallback to individual processing
                    for product_data in batch_products:
                        try:
                            product_create = ProductCreate(**product_data)
                            product_crud.create_product(db, product_create)
                        except Exception as e2:
                            logger.error(f"Error in fallback: {e2}")

            processed_count += len(batch_df)

            # Update progress every 1000 rows for large files (less frequent for performance)
            if processed_count % 1000 == 0:
                import_job_crud.update_import_job_status(
                    db, job_id, ImportStatus.importing, processed_rows=processed_count
                )

        # Final progress update
        import_job_crud.update_import_job_status(
            db, job_id, ImportStatus.completed, processed_rows=processed_count
        )

        # Trigger webhooks for import completion
        try:
            from ..crud import webhook as webhook_crud
            webhook_payload = {
                "event": "import.completed",
                "job_id": job_id,
                "total_rows": total_rows,
                "processed_rows": processed_count,
                "timestamp": "2025-12-20T21:17:00Z"
            }

            # Import the trigger function
            from ..routers.webhooks import trigger_webhooks_background
            trigger_webhooks_background("import.completed", webhook_payload)
        except Exception as webhook_error:
            logger.error(f"Error triggering webhooks for import completion: {webhook_error}")

        # Clean up file
        try:
            os.remove(file_path)
        except Exception:
            pass  # Ignore cleanup errors

        logger.info(f"Import job {job_id} completed successfully")

    except Exception as e:
        logger.error(f"Import job {job_id} failed: {e}")
        import_job_crud.update_import_job_status(
            db, job_id, ImportStatus.failed, error_message=str(e)
        )

        # Trigger webhooks for import failure
        try:
            from ..crud import webhook as webhook_crud
            webhook_payload = {
                "event": "import.failed",
                "job_id": job_id,
                "error_message": str(e),
                "timestamp": "2025-12-20T21:17:00Z"
            }

            # Import the trigger function
            from ..routers.webhooks import trigger_webhooks_background
            trigger_webhooks_background("import.failed", webhook_payload)
        except Exception as webhook_error:
            logger.error(f"Error triggering webhooks for import failure: {webhook_error}")

        # Clean up file on error
        try:
            os.remove(file_path)
        except Exception:
            pass

    finally:
        db.close()
