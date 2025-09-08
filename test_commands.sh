#!/bin/bash

# Individual Test Commands for Phase 1
# Use these commands to run specific tests

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[USAGE]${NC} $1"
}

# Function to show usage
show_usage() {
    echo "Phase 1 Test Commands"
    echo "===================="
    echo ""
    print_warning "Usage: $0 [command]"
    echo ""
    echo "Available commands:"
    echo "  setup          - Set up test environment"
    echo "  backend        - Run backend tests only"
    echo "  frontend       - Run frontend tests only"
    echo "  api            - Run API integration tests only"
    echo "  all            - Run all tests (same as run_phase1_tests.sh)"
    echo "  cleanup        - Clean up test environment"
    echo "  logs           - Show test container logs"
    echo "  status         - Show test container status"
    echo ""
    echo "Examples:"
    echo "  $0 setup          # Set up test databases"
    echo "  $0 backend        # Run only backend tests"
    echo "  $0 frontend       # Run only frontend tests"
    echo "  $0 all            # Run complete test suite"
}

# Setup test environment
setup_test_env() {
    print_info "Setting up test environment..."
    
    # Clean up existing containers
    docker-compose -f docker-compose.test.yml down -v 2>/dev/null || true
    
    # Build test images
    print_info "Building test images..."
    docker-compose -f docker-compose.test.yml build
    
    # Start databases
    print_info "Starting test databases..."
    docker-compose -f docker-compose.test.yml up -d test-db test-redis
    
    # Wait for health checks
    print_info "Waiting for databases to be ready..."
    sleep 15
    
    print_success "Test environment ready!"
}

# Run backend tests only
run_backend_tests() {
    print_info "Running backend tests..."
    
    # Ensure databases are running
    docker-compose -f docker-compose.test.yml up -d test-db test-redis
    sleep 5
    
    # Run backend tests
    docker-compose -f docker-compose.test.yml run --rm backend-test
    
    if [ $? -eq 0 ]; then
        print_success "Backend tests completed successfully!"
    else
        echo "Backend tests failed!"
        exit 1
    fi
}

# Run frontend tests only
run_frontend_tests() {
    print_info "Running frontend tests..."
    
    # Run frontend tests
    docker-compose -f docker-compose.test.yml run --rm frontend-test
    
    if [ $? -eq 0 ]; then
        print_success "Frontend tests completed successfully!"
    else
        echo "Frontend tests failed!"
        exit 1
    fi
}

# Run API integration tests only
run_api_tests() {
    print_info "Running API integration tests..."
    
    # Ensure databases are running
    docker-compose -f docker-compose.test.yml up -d test-db test-redis
    sleep 5
    
    # Run API tests
    docker-compose -f docker-compose.test.yml run --rm --service-ports api-test
    
    if [ $? -eq 0 ]; then
        print_success "API integration tests completed successfully!"
    else
        echo "API integration tests failed!"
        exit 1
    fi
}

# Run all tests
run_all_tests() {
    print_info "Running complete test suite..."
    ./run_phase1_tests.sh
}

# Cleanup test environment
cleanup_test_env() {
    print_info "Cleaning up test environment..."
    docker-compose -f docker-compose.test.yml down -v
    docker system prune -f
    print_success "Test environment cleaned up!"
}

# Show test container logs
show_logs() {
    print_info "Showing test container logs..."
    echo ""
    echo "Available containers:"
    docker-compose -f docker-compose.test.yml ps
    echo ""
    echo "To view logs for a specific container:"
    echo "  docker-compose -f docker-compose.test.yml logs [container-name]"
    echo ""
    echo "Example:"
    echo "  docker-compose -f docker-compose.test.yml logs backend-test"
}

# Show test container status
show_status() {
    print_info "Test container status:"
    docker-compose -f docker-compose.test.yml ps
}

# Main command handler
case "$1" in
    setup)
        setup_test_env
        ;;
    backend)
        run_backend_tests
        ;;
    frontend)
        run_frontend_tests
        ;;
    api)
        run_api_tests
        ;;
    all)
        run_all_tests
        ;;
    cleanup)
        cleanup_test_env
        ;;
    logs)
        show_logs
        ;;
    status)
        show_status
        ;;
    *)
        show_usage
        exit 1
        ;;
esac