# 鍼灸院予約システム - 開発環境セットアップ

LINEミニアプリを使用した鍼灸院予約管理システムの開発環境セットアップガイドです。

## 前提条件

以下のソフトウェアがインストールされている必要があります：

- [Docker](https://docs.docker.com/get-docker/) (20.10以上)
- [Docker Compose](https://docs.docker.com/compose/install/) (2.0以上)
- [Git](https://git-scm.com/)

## クイックスタート

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd acupuncture-booking-system
```

### 2. 開発環境のセットアップ

```bash
# 自動セットアップスクリプトを実行
./setup-dev.sh

# または Makefile を使用
make setup
```

### 3. 環境変数の設定

`.env` ファイルを編集して、LINE API の認証情報を設定してください：

```bash
# LINE API Configuration
LINE_CHANNEL_ACCESS_TOKEN=your-line-channel-access-token
LINE_CHANNEL_SECRET=your-line-channel-secret
LINE_LOGIN_CHANNEL_ID=your-line-login-channel-id
LINE_LOGIN_CHANNEL_SECRET=your-line-login-channel-secret

# React/LIFF Configuration
REACT_APP_LIFF_ID=your-liff-app-id
```

### 4. サービスの起動

```bash
# 全サービスを起動
make up

# または
docker-compose up -d
```

## アクセス情報

開発環境が起動すると、以下のURLでアクセスできます：

| サービス | URL | 説明 |
|---------|-----|------|
| フロントエンド | http://localhost:3000 | React アプリケーション |
| バックエンドAPI | http://localhost:8000 | Django REST API |
| 管理画面 | http://localhost:8000/admin | Django Admin (admin/admin) |
| API ドキュメント | http://localhost:8000/api/docs/ | Swagger UI |
| PostgreSQL | localhost:5432 | データベース |
| Redis | localhost:6379 | キャッシュ・セッション |

## 開発コマンド

### Makefile コマンド

```bash
# ヘルプを表示
make help

# サービス管理
make up          # サービス開始
make down        # サービス停止
make restart     # サービス再起動
make logs        # ログ表示

# 開発作業
make shell-backend   # バックエンドコンテナにシェル接続
make shell-frontend  # フロントエンドコンテナにシェル接続
make migrate         # データベースマイグレーション実行

# テスト
make test-backend    # バックエンドテスト実行
make test-frontend   # フロントエンドテスト実行

# メンテナンス
make clean          # コンテナ・イメージのクリーンアップ
make reset          # 開発環境の完全リセット
```

### Docker Compose コマンド

```bash
# サービス管理
docker-compose up -d              # バックグラウンドで起動
docker-compose down               # 停止
docker-compose restart [service]  # 特定サービスの再起動
docker-compose logs -f [service]  # ログの監視

# 個別サービス操作
docker-compose exec backend bash           # バックエンドシェル
docker-compose exec frontend sh            # フロントエンドシェル
docker-compose exec backend python manage.py shell  # Django シェル

# データベース操作
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
docker-compose exec db psql -U postgres acupuncture_booking
```

## 開発ワークフロー

### バックエンド開発

1. **新しいDjangoアプリの作成**
```bash
make shell-backend
python manage.py startapp <app_name>
```

2. **マイグレーションの作成・実行**
```bash
make shell-backend
python manage.py makemigrations
python manage.py migrate
```

3. **テストの実行**
```bash
make test-backend
```

### フロントエンド開発

1. **新しい依存関係の追加**
```bash
make shell-frontend
npm install <package_name>
```

2. **テストの実行**
```bash
make test-frontend
```

3. **ビルドの確認**
```bash
make shell-frontend
npm run build
```

## トラブルシューティング

### よくある問題

#### 1. ポートが既に使用されている

```bash
# 使用中のポートを確認
lsof -i :3000  # フロントエンド
lsof -i :8000  # バックエンド
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis

# プロセスを終了
kill -9 <PID>
```

#### 2. データベース接続エラー

```bash
# データベースコンテナの状態確認
docker-compose ps db

# データベースログの確認
docker-compose logs db

# データベースの再起動
docker-compose restart db
```

#### 3. 依存関係のエラー

```bash
# コンテナの再ビルド
docker-compose build --no-cache

# ボリュームのクリーンアップ
docker-compose down -v
make clean
```

#### 4. フロントエンドのホットリロードが動作しない

```bash
# 環境変数の確認
echo $CHOKIDAR_USEPOLLING

# コンテナの再起動
docker-compose restart frontend
```

### ログの確認

```bash
# 全サービスのログ
make logs

# 特定サービスのログ
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
docker-compose logs -f redis
```

## ファイル構成

```
acupuncture-booking-system/
├── backend/                 # Django バックエンド
│   ├── Dockerfile.dev      # 開発用 Dockerfile
│   ├── requirements.txt    # Python 依存関係
│   └── ...
├── frontend/               # React フロントエンド
│   ├── Dockerfile.dev     # 開発用 Dockerfile
│   ├── package.json       # Node.js 依存関係
│   └── ...
├── docker-compose.yml     # Docker Compose 設定
├── .env.example          # 環境変数テンプレート
├── .env                  # 環境変数（要作成）
├── Makefile             # 開発コマンド
├── setup-dev.sh         # セットアップスクリプト
└── README.dev.md        # このファイル
```

## 本番環境への準備

開発が完了したら、以下の手順で本番環境にデプロイできます：

1. **環境変数の本番用設定**
2. **Vercel（フロントエンド）へのデプロイ**
3. **Railway/Render（バックエンド）へのデプロイ**
4. **LINE Webhook URLの設定**

詳細は本番デプロイメントガイドを参照してください。