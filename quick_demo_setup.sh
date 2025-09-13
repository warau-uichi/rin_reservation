#!/bin/bash

# Quick Demo Setup Script
# 実際のLINE認証テスト用のクイックセットアップスクリプト

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

print_header() {
    echo ""
    echo "=============================================="
    echo "$1"
    echo "=============================================="
}

print_header "🚀 鍼灸院予約システム - LINE MINI App デモセットアップ"

# Check if Docker is running
print_status "Checking Docker daemon..."
if ! docker info > /dev/null 2>&1; then
    print_error "Docker daemon is not running. Please start Docker."
    exit 1
fi
print_success "Docker daemon is running"

# Check if .env file exists
if [ ! -f ".env" ]; then
    print_warning ".env file not found. Creating template..."
    cat > .env << EOF
# LINE MINI App API 設定 (LINE Developers Console で取得)
LINE_CHANNEL_ACCESS_TOKEN=your_channel_access_token_here
LINE_CHANNEL_SECRET=your_channel_secret_here

# データベース設定
DATABASE_URL=postgresql://postgres:postgres@db:5432/acupuncture_booking

# Redis設定
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

# Django設定
DEBUG=1
SECRET_KEY=demo-secret-key-for-development-only
ALLOWED_HOSTS=localhost,127.0.0.1

# CORS設定（ngrok使用時は追加で設定が必要）
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
EOF
    print_warning "Please update .env file with your LINE MINI App credentials"
    print_warning "For HTTPS demo, add your ngrok URL to ALLOWED_HOSTS and CORS_ALLOWED_ORIGINS"
fi

# Check if frontend .env file exists
if [ ! -f "frontend/.env" ]; then
    print_warning "frontend/.env file not found. Creating template..."
    cat > frontend/.env << EOF
# API設定（ngrok使用時はHTTPS URLに変更）
REACT_APP_API_URL=http://localhost:8000

# LIFF設定 (LINE MINI App チャンネルで取得)
REACT_APP_LIFF_ID=2006843160-VKJwLEZD

# 環境設定
REACT_APP_ENV=development
EOF
    print_warning "Please update frontend/.env file with your LIFF ID from LINE MINI App channel"
    print_warning "For HTTPS demo, update REACT_APP_API_URL to your ngrok API URL"
fi

# Start Docker Compose services
print_status "Starting Docker Compose services..."
docker-compose up -d

# Wait for services to be ready
print_status "Waiting for services to start..."
sleep 15

# Check service health
print_status "Checking service health..."

# Check database
if docker-compose ps db | grep -q "Up"; then
    print_success "Database service is running"
else
    print_error "Database service is not running"
    exit 1
fi

# Check Redis
if docker-compose ps redis | grep -q "Up"; then
    print_success "Redis service is running"
else
    print_error "Redis service is not running"
    exit 1
fi

# Check backend
if docker-compose ps backend | grep -q "Up"; then
    print_success "Backend service is running"
else
    print_error "Backend service is not running"
    exit 1
fi

# Check frontend
if docker-compose ps frontend | grep -q "Up"; then
    print_success "Frontend service is running"
else
    print_error "Frontend service is not running"
    exit 1
fi

# Wait a bit more for services to fully initialize
print_status "Waiting for services to fully initialize..."
sleep 10

# Run database migrations
print_status "Running database migrations..."
docker-compose exec -T backend python manage.py migrate

if [ $? -eq 0 ]; then
    print_success "Database migrations completed"
else
    print_error "Database migrations failed"
    exit 1
fi

# Create demo data
print_status "Creating demo data..."
docker-compose exec -T backend python /app/setup_demo_data.py

if [ $? -eq 0 ]; then
    print_success "Demo data created successfully"
else
    print_error "Demo data creation failed"
    exit 1
fi

# Test API endpoints
print_status "Testing API endpoints..."

# Test services endpoint
if curl -f http://localhost:8000/api/v1/services/ > /dev/null 2>&1; then
    print_success "Services API is responding"
else
    print_warning "Services API may not be ready yet"
fi

# Test staff endpoint
if curl -f http://localhost:8000/api/v1/staff/ > /dev/null 2>&1; then
    print_success "Staff API is responding"
else
    print_warning "Staff API may not be ready yet"
fi

# Test frontend
if curl -f http://localhost:3000 > /dev/null 2>&1; then
    print_success "Frontend is responding"
else
    print_warning "Frontend may not be ready yet"
fi

print_header "✅ セットアップ完了！"

echo ""
print_success "🎉 鍼灸院予約システム（LINE MINI App）のデモ環境が準備できました！"
echo ""
echo "📱 ローカル環境でのアクセス方法:"
echo "   🌐 フロントエンド: http://localhost:3000"
echo "   🔧 バックエンドAPI: http://localhost:8000/api/v1/"
echo "   👨‍💼 管理画面: http://localhost:8000/admin/"
echo "   📚 API ドキュメント: http://localhost:8000/api/docs/"
echo ""
echo "📱 LINE MINI App として動作確認するには:"
echo "   1. LINE_SETUP_GUIDE.md を参照してLINE MINI App チャンネルを作成"
echo "   2. ngrok でHTTPS環境を構築: ngrok http 3000"
echo "   3. .env と frontend/.env ファイルに認証情報とngrok URLを設定"
echo "   4. LIFF の Endpoint URL にngrok URLを設定"
echo "   5. LINEアプリでLIFF URLを開いて動作確認"
echo ""
echo "🧪 作成されたテスト用データ:"
echo "   - サービス: 5種類（鍼灸治療、美容鍼、マッサージ、カッピング、コンビネーション）"
echo "   - スタッフ: 3名（田中美咲、佐藤健太郎、山田花子）"
echo "   - 営業時間: 平日9:00-18:00、土曜9:00-16:00（昼休み12:00-13:00）"
echo "   - デモユーザー: 2名"
echo "   - サンプル予約: 3件"
echo ""
echo "🛠️  管理用コマンド:"
echo "   - ログ確認: docker-compose logs [service-name]"
echo "   - サービス再起動: docker-compose restart [service-name]"
echo "   - 停止: docker-compose down"
echo "   - 完全リセット: docker-compose down -v"
echo ""
echo "🔧 HTTPS環境構築（LINE MINI App用）:"
echo "   - ngrok起動: ngrok http 3000"
echo "   - 取得したHTTPS URLをLIFF設定に反映"
echo "   - 環境変数にngrok URLを追加"
echo ""

# Check if LINE credentials are set
if grep -q "your_channel_access_token_here" .env; then
    print_warning "⚠️  LINE MINI App として動作確認するには .env ファイルの設定が必要です"
    echo "   LINE_SETUP_GUIDE.md を参照してLINE MINI App チャンネルを作成してください"
fi

if grep -q "liff-xxxxxxxxx" frontend/.env; then
    print_warning "⚠️  LIFF機能を使用するには frontend/.env ファイルの設定が必要です"
    echo "   LINE_SETUP_GUIDE.md を参照してLIFF IDを取得してください"
fi

print_status "ローカル環境セットアップが完了しました。"
print_status "LINE MINI App として動作確認する場合は LINE_SETUP_GUIDE.md を参照してください！"