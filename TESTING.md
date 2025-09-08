# Phase 1 Integration Testing Guide

このドキュメントでは、鍼灸院予約システムのPhase 1（MVP）の統合テストの実行方法について説明します。

## 概要

Phase 1のテストは以下の要素をカバーします：

1. **バックエンドAPIの基本テスト** - Django REST Framework APIの動作確認
2. **サービス→スタッフ→時間選択フローのテスト** - 予約フローの統合テスト
3. **フロントエンド予約フローのテスト** - React コンポーネントのテスト
4. **Docker Compose環境での動作確認** - インフラストラクチャのテスト

## 前提条件

- Docker と Docker Compose がインストールされていること
- ポート 3000, 8000, 5432, 6379 が利用可能であること

## テスト実行方法

### 1. 環境確認

まず、Docker Compose環境が正しく動作することを確認します：

```bash
./verify_docker_setup.sh
```

このスクリプトは以下を確認します：
- Docker daemon の動作状況
- 各サービスの起動状況
- データベース接続
- API エンドポイントの応答

### 2. 完全なテストスイートの実行

Phase 1の全テストを実行するには：

```bash
./run_phase1_tests.sh
```

このスクリプトは以下を実行します：
- テスト用データベースの起動
- バックエンドテストの実行
- フロントエンドテストの実行
- API統合テストの実行
- テストレポートの生成

### 3. 個別テストの実行

特定のテストのみを実行したい場合：

```bash
# テスト環境のセットアップ
./test_commands.sh setup

# バックエンドテストのみ
./test_commands.sh backend

# フロントエンドテストのみ
./test_commands.sh frontend

# API統合テストのみ
./test_commands.sh api

# テスト環境のクリーンアップ
./test_commands.sh cleanup
```

### 4. テスト状況の確認

テストコンテナの状況を確認するには：

```bash
# コンテナの状態確認
./test_commands.sh status

# ログの確認
./test_commands.sh logs
```

## テスト内容詳細

### バックエンドテスト

#### Django Unit Tests
- モデルのテスト（User, Service, Staff, Booking等）
- シリアライザーのテスト
- ビューのテスト
- ユーティリティ関数のテスト

#### MVP Implementation Tests
- サービス・スタッフ・予約データの作成テスト
- 空き状況マトリックスの生成テスト
- 予約作成フローのテスト
- 対応可能スタッフ検索のテスト

#### Integration Tests
- LINE認証フローのテスト
- ユーザーモデル機能のテスト
- API認証のテスト

#### Phase 1 Comprehensive Tests
- 完全な予約フローの統合テスト
- フロントエンド予約フローのシミュレーション
- Docker環境での動作確認

### フロントエンドテスト

#### React Component Tests
- BookingFlow コンポーネントのテスト
- サービス選択からの完全フローテスト
- エラーハンドリングのテスト
- 複数時間枠サービスのテスト

#### API Integration Tests
- API クライアントのテスト
- 認証フローのテスト
- エラーレスポンスの処理テスト

### API統合テスト

#### Endpoint Tests
- `/api/v1/services/` - サービス一覧API
- `/api/v1/staff/` - スタッフ一覧API
- `/api/v1/bookings/availability-matrix/` - 空き状況マトリックスAPI
- `/api/schema/` - OpenAPI スキーマ

## テスト結果の確認

### テストレポート

テスト実行後、以下のレポートが生成されます：

- `phase1_test_report.md` - 完全なテスト結果レポート
- `docker_environment_report.md` - Docker環境の状態レポート

### カバレッジレポート

テストカバレッジは以下で確認できます：

- **バックエンド**: Django テストフレームワークによるカバレッジ
- **フロントエンド**: Jest によるカバレッジレポート

## トラブルシューティング

### よくある問題

#### 1. ポートが使用中
```bash
# 使用中のポートを確認
lsof -i :8000
lsof -i :3000
lsof -i :5432

# Docker Compose を停止
docker-compose down -v
```

#### 2. データベース接続エラー
```bash
# データベースコンテナの再起動
docker-compose restart db

# マイグレーションの実行
docker-compose exec backend python manage.py migrate
```

#### 3. フロントエンドビルドエラー
```bash
# node_modules の再インストール
docker-compose exec frontend rm -rf node_modules
docker-compose exec frontend npm install
```

#### 4. テストが失敗する場合
```bash
# テスト環境のクリーンアップ
./test_commands.sh cleanup

# 環境の再セットアップ
./test_commands.sh setup

# 個別テストの実行で問題を特定
./test_commands.sh backend
./test_commands.sh frontend
./test_commands.sh api
```

### ログの確認

詳細なログを確認するには：

```bash
# 全サービスのログ
docker-compose -f docker-compose.test.yml logs

# 特定のサービスのログ
docker-compose -f docker-compose.test.yml logs backend-test
docker-compose -f docker-compose.test.yml logs frontend-test

# リアルタイムログ
docker-compose -f docker-compose.test.yml logs -f backend-test
```

## 継続的インテグレーション

### GitHub Actions での実行

`.github/workflows/phase1-tests.yml` を作成して、CI/CD パイプラインでテストを実行できます：

```yaml
name: Phase 1 Integration Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Run Phase 1 Tests
      run: |
        chmod +x run_phase1_tests.sh
        ./run_phase1_tests.sh
    
    - name: Upload Test Report
      uses: actions/upload-artifact@v3
      with:
        name: test-report
        path: phase1_test_report.md
```

## 次のステップ

Phase 1のテストが全て成功したら：

1. **ステージング環境へのデプロイ**
2. **ユーザー受け入れテスト**
3. **Phase 2の開発開始** - 顧客予約管理機能

## サポート

テストに関する問題や質問がある場合は、以下を確認してください：

1. このドキュメントのトラブルシューティングセクション
2. 生成されたテストレポート
3. Docker コンテナのログ
4. 各テストファイルのコメント

---

**注意**: テストは開発環境でのみ実行し、本番環境では実行しないでください。