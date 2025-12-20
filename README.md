# Product Importer System

A comprehensive product data management system with a modern web interface for importing large CSV files asynchronously, featuring real-time progress tracking, bulk operations, and enterprise-grade UI.

## ✨ Features

### 🚀 Core Functionality
- **Asynchronous CSV Import**: Handle large CSV files (~500k rows) without HTTP timeouts
- **Real-time Progress**: Server-Sent Events (SSE) for live progress updates
- **Idempotent Imports**: SKU-based deduplication ensures safe re-imports
- **Scalable Architecture**: Event-driven with Celery workers and Redis
- **RESTful API**: Full CRUD operations for products with pagination and filtering

### 🎨 Modern Web Interface
- **Professional UI**: Fulfil.io-inspired design with vibrant gradients and modern typography
- **Bulk Operations**: Select multiple products and delete them in one action
- **Smooth Navigation**: Seamless scrolling between sections with animated transitions
- **Responsive Design**: Mobile-first approach that works on all devices
- **Real-time Updates**: Live progress bars and status indicators
- **Interactive Tables**: Sortable, searchable product tables with pagination

### 🛠️ Production Ready
- **Error Handling**: Comprehensive error management with user-friendly messages
- **Security**: Proper input validation and secure file handling
- **Performance**: Optimized queries and efficient data processing
- **Docker Ready**: Complete containerized deployment with health checks
- **Monitoring**: Celery Flower dashboard for task monitoring

## Architecture

```
[ FastAPI Web Server ]     [ PostgreSQL ]
         |                        |
         | HTTP Requests          | Products
         v                        | Import Jobs
[ Redis / Celery ]         | Webhooks
         |
         | Async Tasks
         v
[ Celery Workers ] --> Process CSV --> Update DB
```

## Quick Start with Docker 🐳

### Prerequisites

- Docker and Docker Compose
- At least 4GB RAM available

### Installation & Running

```bash
# Clone the repository and navigate to it
cd product-importer

# Initialize the database (first time only)
docker-compose --profile init up db-init

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api worker
```

### Services Available

- **Web UI**: http://localhost:8000 (Complete web interface)
  - Modern, responsive design inspired by Fulfil.io
  - Drag & drop CSV upload with real-time progress
  - Bulk product selection and deletion
  - Smooth section navigation
  - Mobile-optimized interface
- **API Docs**: http://localhost:8000/docs (FastAPI auto-generated documentation)
- **Flower** (Celery monitoring): http://localhost:5555
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### Stop Services

```bash
docker-compose down
```

## Alternative: Local Development

### Prerequisites

- Python 3.9+
- PostgreSQL
- Redis (for Celery)

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start the API server
python run.py

# In another terminal, start Celery worker
celery -A app.workers.celery_app worker --loglevel=info
```

### API Endpoints

#### Products
- `GET /api/v1/products/` - List products (paginated, filterable)
- `POST /api/v1/products/` - Create product
- `GET /api/v1/products/{id}` - Get product by ID
- `PUT /api/v1/products/{id}` - Update product
- `DELETE /api/v1/products/{id}` - Delete product
- `DELETE /api/v1/products/` - Delete all products

#### CSV Import
- `POST /api/v1/upload/csv` - Upload CSV file for import

#### Progress Tracking
- `GET /api/v1/jobs/{job_id}/events` - SSE progress stream
- `GET /api/v1/jobs/{job_id}` - Get job status

### CSV Format

```csv
sku,name,description,price,active
PROD-001,Wireless Headphones,High-quality wireless headphones,199.99,true
PROD-002,Gaming Mouse,Ergonomic gaming mouse,79.99,true
```

### Testing

#### Automated Testing
Run the comprehensive test script to verify everything works:

```bash
./test_docker.sh
```

This script will:
- Start all services
- Test API health
- Upload the test CSV file
- Monitor import progress
- Verify products were imported correctly

#### Manual Testing

Upload the provided `test_data.csv` file to test the import functionality:

```bash
curl -X POST "http://localhost:8000/api/v1/upload/csv" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_data.csv"
```

## Configuration

Environment variables:
- `DATABASE_URL`: Database connection string (default: SQLite)
- `REDIS_URL`: Redis connection string (default: redis://localhost:6379/0)

## Production Deployment

1. Use PostgreSQL instead of SQLite
2. Configure Redis cluster for high availability
3. Set up multiple Celery workers
4. Use a reverse proxy (nginx) for the API
5. Implement proper monitoring and logging

## Key Design Decisions

- **Async-first**: All long operations are asynchronous
- **Database as source of truth**: Progress stored in DB, not memory
- **Idempotent imports**: SKU-based upsert prevents duplicates
- **Streaming processing**: CSV files processed in batches to manage memory
- **SSE for progress**: Simple, one-way real-time updates

This system demonstrates production-level backend engineering with proper separation of concerns, scalability considerations, and robust error handling.
