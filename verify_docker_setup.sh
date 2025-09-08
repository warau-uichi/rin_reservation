#!/bin/bash

# Docker Compose Environment Verification Script
# Verifies that the development environment is working correctly

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_status "🐳 Verifying Docker Compose Environment"
echo "========================================"

# Check if Docker is running
print_status "Checking Docker daemon..."
if ! docker info > /dev/null 2>&1; then
    print_error "Docker daemon is not running. Please start Docker."
    exit 1
fi
print_success "Docker daemon is running"

# Check if Docker Compose is available
print_status "Checking Docker Compose..."
if ! command -v docker-compose > /dev/null 2>&1; then
    print_error "Docker Compose is not installed."
    exit 1
fi
print_success "Docker Compose is available"

# Start the development environment
print_status "Starting development environment..."
docker-compose up -d

# Wait for services to be ready
print_status "Waiting for services to start..."
sleep 30

# Check service health
print_status "Checking service health..."

# Check database
if docker-compose ps db | grep -q "healthy"; then
    print_success "Database is healthy"
else
    print_warning "Database may not be fully ready yet"
fi

# Check Redis
if docker-compose ps redis | grep -q "healthy"; then
    print_success "Redis is healthy"
else
    print_warning "Redis may not be fully ready yet"
fi

# Check backend
if docker-compose ps backend | grep -q "Up"; then
    print_success "Backend service is running"
    
    # Test backend API
    print_status "Testing backend API..."
    sleep 10
    
    if curl -f http://localhost:8000/api/v1/services/ > /dev/null 2>&1; then
        print_success "Backend API is responding"
    else
        print_warning "Backend API may not be ready yet (this is normal on first startup)"
    fi
else
    print_error "Backend service is not running"
fi

# Check frontend
if docker-compose ps frontend | grep -q "Up"; then
    print_success "Frontend service is running"
    
    # Test frontend
    print_status "Testing frontend..."
    sleep 5
    
    if curl -f http://localhost:3000 > /dev/null 2>&1; then
        print_success "Frontend is responding"
    else
        print_warning "Frontend may not be ready yet (this is normal on first startup)"
    fi
else
    print_error "Frontend service is not running"
fi

# Check Celery services
if docker-compose ps celery | grep -q "Up"; then
    print_success "Celery worker is running"
else
    print_warning "Celery worker is not running"
fi

if docker-compose ps celery-beat | grep -q "Up"; then
    print_success "Celery beat scheduler is running"
else
    print_warning "Celery beat scheduler is not running"
fi

# Show service status
print_status "Current service status:"
docker-compose ps

# Show logs for any failed services
print_status "Checking for any service errors..."
failed_services=$(docker-compose ps --services --filter "status=exited")

if [ -n "$failed_services" ]; then
    print_warning "Some services have exited. Showing logs:"
    for service in $failed_services; do
        echo ""
        print_warning "Logs for $service:"
        docker-compose logs --tail=20 "$service"
    done
else
    print_success "All services are running"
fi

# Test database connectivity from backend
print_status "Testing database connectivity..."
if docker-compose exec -T backend python -c "
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acupuncture_booking.settings')
django.setup()
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute('SELECT 1')
    result = cursor.fetchone()
    assert result[0] == 1
print('Database connection successful')
" 2>/dev/null; then
    print_success "Database connectivity verified"
else
    print_warning "Database connectivity test failed (may need migration)"
    
    print_status "Running database migrations..."
    docker-compose exec -T backend python manage.py migrate
    
    if [ $? -eq 0 ]; then
        print_success "Database migrations completed"
    else
        print_error "Database migrations failed"
    fi
fi

# Test Redis connectivity
print_status "Testing Redis connectivity..."
if docker-compose exec -T backend python -c "
from django.core.cache import cache
cache.set('test_key', 'test_value', 30)
value = cache.get('test_key')
assert value == 'test_value'
print('Redis connection successful')
" 2>/dev/null; then
    print_success "Redis connectivity verified"
else
    print_warning "Redis connectivity test failed"
fi

# Generate environment report
print_status "Generating environment report..."

cat > docker_environment_report.md << EOF
# Docker Compose Environment Report

Generated on: $(date)

## Service Status

$(docker-compose ps)

## Service Health Summary

- **Database**: $(docker-compose ps db | grep -q "healthy" && echo "✅ Healthy" || echo "⚠️ Not Ready")
- **Redis**: $(docker-compose ps redis | grep -q "healthy" && echo "✅ Healthy" || echo "⚠️ Not Ready")
- **Backend**: $(docker-compose ps backend | grep -q "Up" && echo "✅ Running" || echo "❌ Not Running")
- **Frontend**: $(docker-compose ps frontend | grep -q "Up" && echo "✅ Running" || echo "❌ Not Running")
- **Celery Worker**: $(docker-compose ps celery | grep -q "Up" && echo "✅ Running" || echo "⚠️ Not Running")
- **Celery Beat**: $(docker-compose ps celery-beat | grep -q "Up" && echo "✅ Running" || echo "⚠️ Not Running")

## Access URLs

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs/
- **Admin Panel**: http://localhost:8000/admin/

## Database Connection

- **Host**: localhost
- **Port**: 5432
- **Database**: acupuncture_booking
- **Username**: postgres

## Redis Connection

- **Host**: localhost
- **Port**: 6379

## Next Steps

1. **Access the application**: Open http://localhost:3000 in your browser
2. **Run tests**: Use \`./run_phase1_tests.sh\` to run comprehensive tests
3. **View API docs**: Visit http://localhost:8000/api/docs/ for API documentation
4. **Monitor logs**: Use \`docker-compose logs -f [service-name]\` to monitor service logs

## Troubleshooting

If services are not starting properly:

1. Check Docker daemon is running
2. Ensure ports 3000, 8000, 5432, 6379 are not in use
3. Run \`docker-compose down -v\` and \`docker-compose up -d\` to restart
4. Check logs with \`docker-compose logs [service-name]\`

EOF

print_success "Environment report generated: docker_environment_report.md"

echo ""
echo "========================================"
print_success "🎉 Docker Compose Environment Verification Complete!"
echo "========================================"

print_status "Environment Summary:"
print_status "  🐳 Docker: Running"
print_status "  📊 Services: $(docker-compose ps --services | wc -l | tr -d ' ') total"
print_status "  🌐 Frontend: http://localhost:3000"
print_status "  🔧 Backend: http://localhost:8000"
print_status "  📚 API Docs: http://localhost:8000/api/docs/"

print_status ""
print_status "Ready to run Phase 1 tests with: ./run_phase1_tests.sh"
print_status "Or use individual test commands with: ./test_commands.sh"