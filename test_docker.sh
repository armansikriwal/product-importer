#!/bin/bash

# Test script for Docker setup
set -e

echo "🚀 Testing Product Importer Docker Setup"
echo "========================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker is running"

# Build and start services
echo "🏗️ Building and starting services..."
docker-compose down -v 2>/dev/null || true
docker-compose --profile init up db-init
docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check if services are running
if ! docker-compose ps | grep -q "Up"; then
    echo "❌ Services failed to start"
    docker-compose logs
    exit 1
fi

echo "✅ Services are running"

# Test API health
echo "🏥 Testing API health..."
if ! curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "❌ API health check failed"
    docker-compose logs api
    exit 1
fi

echo "✅ API is healthy"

# Test CSV upload
echo "📤 Testing CSV upload..."
response=$(curl -s -X POST "http://localhost:8000/api/v1/upload/csv" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_data.csv")

if ! echo "$response" | jq -e '.job_id' > /dev/null 2>&1; then
    echo "❌ CSV upload failed"
    echo "Response: $response"
    exit 1
fi

job_id=$(echo "$response" | jq -r '.job_id')
echo "✅ CSV upload successful, job ID: $job_id"

# Wait for import to complete
echo "⏳ Waiting for import to complete..."
for i in {1..30}; do
    status=$(curl -s "http://localhost:8000/api/v1/jobs/$job_id" | jq -r '.status')
    if [ "$status" = "completed" ]; then
        break
    elif [ "$status" = "failed" ]; then
        echo "❌ Import failed"
        exit 1
    fi
    echo "Status: $status, waiting..."
    sleep 2
done

if [ "$status" != "completed" ]; then
    echo "❌ Import did not complete in time"
    exit 1
fi

echo "✅ Import completed successfully"

# Test products endpoint
echo "📦 Testing products endpoint..."
products=$(curl -s "http://localhost:8000/api/v1/products/")
count=$(echo "$products" | jq -r '.total')

if [ "$count" -lt 1 ]; then
    echo "❌ No products found"
    echo "Response: $products"
    exit 1
fi

echo "✅ Found $count products"

echo ""
echo "🎉 All tests passed! Product Importer is working correctly."
echo ""
echo "Useful commands:"
echo "- View logs: docker-compose logs -f"
echo "- Stop services: docker-compose down"
echo "- API docs: http://localhost:8000/docs"
echo "- Celery monitoring: http://localhost:5555"
