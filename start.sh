#!/bin/bash

echo "=========================================="
echo "  AI Resume Screening Tool - Startup"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

echo "✓ Docker is running"
echo ""

# Stop any existing containers
echo "Stopping existing containers..."
docker-compose down

echo ""
echo "Starting services..."
echo "  - PostgreSQL (Database)"
echo "  - Redis (Cache)"
echo "  - Qdrant (Vector DB)"
echo "  - HR Screening API"
echo ""

# Start services
docker-compose up -d

echo ""
echo "Waiting for services to be healthy..."
sleep 10

# Check health
echo ""
echo "Checking service health..."

if curl -s http://localhost:8000/health > /dev/null; then
    echo "✓ API is healthy"
else
    echo "⚠ API may still be starting up..."
fi

echo ""
echo "=========================================="
echo "  Services Started Successfully!"
echo "=========================================="
echo ""
echo "Access Points:"
echo "  - API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Health Check: http://localhost:8000/health"
echo ""
echo "Useful Commands:"
echo "  - View logs: docker-compose logs -f"
echo "  - Stop services: docker-compose down"
echo "  - Run tests: python test_api.py"
echo ""
echo "=========================================="
