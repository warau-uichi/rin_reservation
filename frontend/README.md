# 鍼灸院予約システム - フロントエンド

LINEミニアプリ（LIFF）を使用した鍼灸院予約システムのReactフロントエンドです。

## 技術スタック

- **React 18** with TypeScript
- **LIFF SDK v2** - LINE Front-end Framework
- **Tailwind CSS** + **Headless UI** - UIコンポーネント
- **React Router** - ルーティング
- **React Query** - サーバー状態管理
- **Orval** - OpenAPI からのAPIクライアント自動生成
- **Axios** - HTTP クライアント

## セットアップ

### 1. 依存関係のインストール

```bash
npm install
```

### 2. 環境変数の設定

`.env` ファイルを作成し、以下の変数を設定してください：

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_LIFF_ID=your-liff-id-here
REACT_APP_ENV=development
```

### 3. APIクライアントの生成

バックエンドのOpenAPIスキーマからTypeScriptクライアントを生成：

```bash
npm run generate-api
```

### 4. 開発サーバーの起動

```bash
npm start
```

## 主要機能

### 認証システム
- LINE Login による OAuth 2.0 認証
- JWT トークンベースの認証
- 自動トークンリフレッシュ
- 認証状態の管理

### コンポーネント構成

```
src/
├── components/
│   ├── auth/           # 認証関連コンポーネント
│   ├── layout/         # レイアウトコンポーネント
│   ├── dashboard/      # ダッシュボード
│   └── common/         # 共通コンポーネント
├── contexts/           # React Context
├── api/               # API クライアント
├── config/            # 設定ファイル
└── types/             # TypeScript 型定義
```

### LIFF 設定

LIFF アプリの設定は `src/config/liff.ts` で管理されています：

```typescript
export const LIFF_CONFIG = {
  liffId: process.env.REACT_APP_LIFF_ID || 'your-liff-id-here',
  apiBaseUrl: process.env.REACT_APP_API_URL || 'http://localhost:8000',
};
```

### 認証フロー

1. LIFF SDK の初期化
2. LINE ログイン状態の確認
3. LINE アクセストークンの取得
4. バックエンドでの JWT トークン交換
5. JWT トークンの保存と管理

## 開発コマンド

```bash
# 開発サーバー起動
npm start

# ビルド
npm build

# テスト実行
npm test

# APIクライアント生成
npm run generate-api
```

## Docker での開発

### Docker Compose を使用した開発環境

プロジェクトルートで以下のコマンドを実行：

```bash
# 全サービスを起動
docker-compose up -d

# フロントエンドのみ再ビルド
docker-compose build --no-cache frontend

# APIクライアント生成（Docker環境）
docker-compose exec frontend npm run generate-api:docker

# ログ確認
docker-compose logs frontend

# 停止
docker-compose down
```

### Docker環境でのテスト

```bash
# 自動テストスクリプトを実行
./test-docker-setup.sh
```

## デプロイ

### Vercel デプロイ

1. Vercel アカウントでプロジェクトを作成
2. 環境変数を設定：
   - `REACT_APP_API_URL`: 本番APIのURL
   - `REACT_APP_LIFF_ID`: 本番LIFFアプリのID
3. デプロイ実行

### 環境変数（本番）

```env
REACT_APP_API_URL=https://your-api-domain.com
REACT_APP_LIFF_ID=your-production-liff-id
REACT_APP_ENV=production
```

## トラブルシューティング

### LIFF 初期化エラー
- LIFF ID が正しく設定されているか確認
- LINE Developers Console でドメインが登録されているか確認

### API 接続エラー
- バックエンドサーバーが起動しているか確認
- CORS 設定が正しいか確認
- API URL が正しいか確認

### ビルドエラー
- TypeScript エラーを確認
- 依存関係が正しくインストールされているか確認