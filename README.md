# Product Importer

A production-ready FastAPI application for importing products from CSV files with real-time progress tracking and webhook notifications.

## Features

- 🚀 **FastAPI**: High-performance REST API with automatic OpenAPI docs
- 📊 **CSV Import**: Async processing with progress tracking via Server-Sent Events
- 🗄️ **PostgreSQL**: Robust database with SQLAlchemy ORM and Alembic migrations
- 🔄 **Celery + Redis**: Background task processing for large file imports
- 🪝 **Webhooks**: Real-time event notifications for import completion
- 🐳 **Docker**: Complete containerization with multi-stage builds
- 📈 **Monitoring**: Health checks, logging, and Flower for Celery monitoring

## Quick Start

### Development Setup

1. **Clone and setup:**
   ```bash
   git clone <repository-url>
   cd product-importer
   cp .env.example .env
   # Edit .env with your database credentials
   ```

2. **Run with Docker Compose:**
   ```bash
   # Initialize database
   docker-compose --profile init run --rm db-init

   # Start all services
   docker-compose up -d

   # Optional: Start monitoring
   docker-compose --profile monitoring up -d
   ```

3. **API Documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc
   - Flower (Celery monitoring): http://localhost:5555

### Production Deployment

1. **Environment Setup:**
   ```bash
   export POSTGRES_PASSWORD=your_secure_password
   docker-compose -f docker-compose.yml up -d
   ```

2. **Health Check:**
   ```bash
   curl http://localhost:8000/health
   ```

## API Endpoints

### CSV Import
- `POST /api/v1/csv` - Upload CSV file for import
- `GET /api/v1/jobs/{job_id}/events` - SSE progress stream
- `GET /api/v1/jobs/{job_id}` - Get job status

### Product Management
- `GET /api/v1/products` - List products (paginated, searchable)
- `POST /api/v1/products` - Create product (upsert by SKU)
- `GET /api/v1/products/{id}` - Get product by ID
- `PUT /api/v1/products/{id}` - Update product
- `DELETE /api/v1/products/{id}` - Delete product
- `DELETE /api/v1/products` - Delete all products

### Webhooks
- `GET /api/v1/webhooks` - List webhooks
- `POST /api/v1/webhooks` - Create webhook
- `POST /api/v1/webhooks/test/{id}` - Test webhook

## CSV Format

Expected CSV columns:
```csv
sku,name,description,price,active
PROD001,Sample Product,Description here,29.99,true
PROD002,Another Product,Different description,49.99,false
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `sqlite:///./test.db` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `ENVIRONMENT` | App environment | `development` |
| `POSTGRES_PASSWORD` | PostgreSQL password | `changeme123` |

## Docker Services

- **api**: FastAPI application server
- **worker**: Celery background task worker
- **postgres**: PostgreSQL database
- **redis**: Redis cache and message broker
- **beat**: Celery periodic task scheduler (optional)
- **flower**: Celery monitoring dashboard (optional)

## Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start development server
python run.py

# Start Celery worker
celery -A app.workers.celery_app worker --loglevel=info
```

## Monitoring & Logs

```bash
# View application logs
docker-compose logs api

# View worker logs
docker-compose logs worker

# View all logs
docker-compose logs

# Access Flower dashboard
open http://localhost:5555
```
