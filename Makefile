# Makefile for Acupuncture Booking System Development

.PHONY: help build up down restart logs shell-backend shell-frontend test clean

# Default target
help:
	@echo "🏥 Acupuncture Booking System - Development Commands"
	@echo "=================================================="
	@echo ""
	@echo "Setup Commands:"
	@echo "  setup          Setup development environment"
	@echo "  build          Build all Docker containers"
	@echo ""
	@echo "Service Management:"
	@echo "  up             Start all services"
	@echo "  down           Stop all services"
	@echo "  restart        Restart all services"
	@echo "  logs           Show logs for all services"
	@echo ""
	@echo "Development:"
	@echo "  shell-backend  Open shell in backend container"
	@echo "  shell-frontend Open shell in frontend container"
	@echo "  migrate        Run Django migrations"
	@echo "  collectstatic  Collect static files"
	@echo ""
	@echo "Testing:"
	@echo "  test-backend   Run backend tests"
	@echo "  test-frontend  Run frontend tests"
	@echo ""
	@echo "Maintenance:"
	@echo "  clean          Clean up containers and volumes"
	@echo "  reset          Reset entire development environment"

# Setup development environment
setup:
	@echo "🚀 Setting up development environment..."
	@chmod +x setup-dev.sh
	@./setup-dev.sh

# Build containers
build:
	@echo "🐳 Building Docker containers..."
	@docker-compose build

# Start services
up:
	@echo "▶️  Starting services..."
	@docker-compose up -d

# Stop services
down:
	@echo "⏹️  Stopping services..."
	@docker-compose down

# Restart services
restart:
	@echo "🔄 Restarting services..."
	@docker-compose restart

# Show logs
logs:
	@echo "📋 Showing logs..."
	@docker-compose logs -f

# Backend shell
shell-backend:
	@echo "🐍 Opening backend shell..."
	@docker-compose exec backend bash

# Frontend shell
shell-frontend:
	@echo "⚛️  Opening frontend shell..."
	@docker-compose exec frontend sh

# Run migrations
migrate:
	@echo "🔄 Running migrations..."
	@docker-compose exec backend python manage.py migrate

# Collect static files
collectstatic:
	@echo "📁 Collecting static files..."
	@docker-compose exec backend python manage.py collectstatic --noinput

# Run backend tests
test-backend:
	@echo "🧪 Running backend tests..."
	@docker-compose exec backend python manage.py test

# Run frontend tests
test-frontend:
	@echo "🧪 Running frontend tests..."
	@docker-compose exec frontend npm test -- --run

# Clean up
clean:
	@echo "🧹 Cleaning up containers and images..."
	@docker-compose down -v
	@docker system prune -f

# Reset environment
reset: clean
	@echo "🔄 Resetting development environment..."
	@docker-compose down -v --remove-orphans
	@docker volume prune -f
	@make setup