#!/bin/bash

# Health Check Script for Acupuncture Booking System

set -e

echo "🏥 Health Check - Acupuncture Booking System"
echo "==========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check service health
check_service() {
    local service=$1
    local url=$2
    local expected_status=${3:-200}
    
    echo -n "Checking $service... "
    
    if curl -s -o /dev/null -w "%{http_code}" "$url" | grep -q "$expected_status"; then
        echo -e "${GREEN}✅ OK${NC}"
        return 0
    else
        echo -e "${RED}❌ FAILED${NC}"
        return 1
    fi
}

# Function to check Docker service
check_docker_service() {
    local service=$1
    echo -n "Checking Docker service $service... "
    
    if docker-compose ps "$service" | grep -q "Up"; then
        echo -e "${GREEN}✅ Running${NC}"
        return 0
    else
        echo -e "${RED}❌ Not running${NC}"
        return 1
    fi
}

echo ""
echo "📋 Docker Services Status:"
echo "------------------------"

# Check Docker services
check_docker_service "db"
check_docker_service "redis"
check_docker_service "backend"
check_docker_service "frontend"
check_docker_service "celery"
check_docker_service "celery-beat"

echo ""
echo "🌐 HTTP Services Status:"
echo "----------------------"

# Check HTTP services
check_service "Frontend (React)" "http://localhost:3000"
check_service "Backend API" "http://localhost:8000/api/v1/"
check_service "Django Admin" "http://localhost:8000/admin/"
check_service "API Documentation" "http://localhost:8000/api/docs/"

echo ""
echo "🔍 Database & Cache Status:"
echo "-------------------------"

# Check database connection
echo -n "Checking PostgreSQL connection... "
if docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Connected${NC}"
else
    echo -e "${RED}❌ Connection failed${NC}"
fi

# Check Redis connection
echo -n "Checking Redis connection... "
if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Connected${NC}"
else
    echo -e "${RED}❌ Connection failed${NC}"
fi

echo ""
echo "✅ Health check completed!"