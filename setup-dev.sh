#!/bin/bash

# Development Environment Setup Script for Acupuncture Booking System

set -e

echo "🏥 Setting up Acupuncture Booking System Development Environment"
echo "=============================================================="

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "✅ .env file created. Please update it with your actual values."
else
    echo "✅ .env file already exists."
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p backend/logs
mkdir -p frontend/public
mkdir -p data/postgres
mkdir -p data/redis

# Build and start services
echo "🐳 Building Docker containers..."
docker-compose build

echo "🚀 Starting development environment..."
docker-compose up -d db redis

echo "⏳ Waiting for database to be ready..."
sleep 10

echo "🔄 Running database migrations..."
docker-compose run --rm backend python manage.py migrate

echo "👤 Creating superuser (admin/admin)..."
docker-compose run --rm backend python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin');
    print('Superuser created: admin/admin')
else:
    print('Superuser already exists')
"

echo "🎯 Starting all services..."
docker-compose up -d

echo ""
echo "🎉 Development environment is ready!"
echo ""
echo "📋 Available services:"
echo "   • Frontend (React):     http://localhost:3000"
echo "   • Backend API (Django): http://localhost:8000"
echo "   • Admin Panel:          http://localhost:8000/admin (admin/admin)"
echo "   • API Documentation:    http://localhost:8000/api/docs/"
echo "   • PostgreSQL:           localhost:5432"
echo "   • Redis:                localhost:6379"
echo ""
echo "🔧 Useful commands:"
echo "   • View logs:            docker-compose logs -f"
echo "   • Stop services:        docker-compose down"
echo "   • Restart services:     docker-compose restart"
echo "   • Shell into backend:   docker-compose exec backend bash"
echo "   • Shell into frontend:  docker-compose exec frontend sh"
echo ""
echo "📝 Don't forget to:"
echo "   1. Update .env file with your LINE API credentials"
echo "   2. Configure LIFF app ID in .env"
echo "   3. Set up LINE webhook URL: http://your-domain/api/v1/line/webhook/"
echo ""