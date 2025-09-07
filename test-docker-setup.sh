#!/bin/bash

echo "🧪 Testing Docker Setup for Acupuncture Booking System"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✅ $2${NC}"
    else
        echo -e "${RED}❌ $2${NC}"
        exit 1
    fi
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Test 1: Check if all containers are running
print_info "Checking container status..."
docker-compose ps --format "table {{.Name}}\t{{.Status}}" | grep -E "(acupuncture_frontend|acupuncture_backend|acupuncture_db|acupuncture_redis)"
print_status $? "All containers are running"

# Test 2: Test frontend accessibility
print_info "Testing frontend accessibility..."
FRONTEND_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000)
if [ "$FRONTEND_RESPONSE" = "200" ]; then
    print_status 0 "Frontend is accessible at http://localhost:3000"
else
    print_status 1 "Frontend is not accessible (HTTP $FRONTEND_RESPONSE)"
fi

# Test 3: Test backend API documentation
print_info "Testing backend API documentation..."
BACKEND_DOCS_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/docs/)
if [ "$BACKEND_DOCS_RESPONSE" = "200" ]; then
    print_status 0 "Backend API docs are accessible at http://localhost:8000/api/docs/"
else
    print_status 1 "Backend API docs are not accessible (HTTP $BACKEND_DOCS_RESPONSE)"
fi

# Test 4: Test API schema endpoint
print_info "Testing API schema endpoint..."
SCHEMA_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/schema/)
if [ "$SCHEMA_RESPONSE" = "200" ]; then
    print_status 0 "API schema is accessible at http://localhost:8000/api/schema/"
else
    print_status 1 "API schema is not accessible (HTTP $SCHEMA_RESPONSE)"
fi

# Test 5: Test API client generation in Docker
print_info "Testing API client generation in Docker..."
docker-compose exec -T frontend npm run generate-api:docker > /dev/null 2>&1
print_status $? "API client generation works in Docker"

# Test 6: Check if frontend can build successfully
print_info "Testing frontend build in Docker..."
docker-compose exec -T frontend npm run build > /dev/null 2>&1
print_status $? "Frontend builds successfully in Docker"

# Test 7: Check if frontend is serving content
print_info "Verifying frontend is serving React content..."
FRONTEND_CONTENT=$(curl -s http://localhost:3000 | grep -c "鍼灸院予約システム")
if [ "$FRONTEND_CONTENT" -gt 0 ]; then
    print_status 0 "Frontend is serving React application correctly"
else
    print_status 1 "Frontend is not serving expected content"
fi

# Test 8: Verify LIFF and React Query dependencies
print_info "Verifying key dependencies are installed..."
docker-compose exec -T frontend npm list @line/liff @tanstack/react-query orval > /dev/null 2>&1
print_status $? "Key dependencies (@line/liff, @tanstack/react-query, orval) are installed"

echo ""
echo "🎉 All tests passed! Docker setup is working correctly."
echo ""
echo "📋 Summary:"
echo "- Frontend: http://localhost:3000"
echo "- Backend API Docs: http://localhost:8000/api/docs/"
echo "- Backend Admin: http://localhost:8000/admin/"
echo ""
echo "🔧 Useful commands:"
echo "- View logs: docker-compose logs [service]"
echo "- Restart service: docker-compose restart [service]"
echo "- Generate API client: docker-compose exec frontend npm run generate-api:docker"
echo "- Stop all: docker-compose down"