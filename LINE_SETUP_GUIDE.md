# LINE MINI App デモセットアップガイド

このドキュメントでは、鍼灸院予約システムをLINE MINI App（LIFF）として実際のLINEアプリ上で動作確認するための具体的な手順を説明します。すべてLINE公式ドキュメントに基づいた最新情報を活用しています。

## 前提条件

- LINEアカウントを持っていること
- LINE Developers Consoleにアクセスできること
- Docker と Docker Compose がインストールされていること
- ローカル環境でMVPまで開発完成済み

## ステップごとの手順

### 1. LINE Developers で「LINE MINI App チャンネル」を作成する

1. **LINE Developers Console にログイン**
   - [LINE Developers Console](https://developers.line.biz/console/) にアクセス
   - LINEアカウントでログイン
   - プロバイダーを選択（新規作成も可能）

2. **LINE MINI App チャンネルを作成**
   - 「Channels」→「Create a new channel」→「**LINE MINI App**」を選択
   - チャンネル情報を入力：
     - **Channel name**: `鍼灸院予約システム`
     - **Channel description**: `鍼灸院の予約管理システム`
     - **Category**: `Medical/Healthcare`
     - **Subcategory**: `Medical Services`
   - 規約やプライバシーポリシー、提供地域（日本など）の設定
   - 「Create」をクリック

3. **内部チャンネルの確認**
   - 作成すると、内部に **Developing / Review / Published** の3つの内部チャンネルが自動生成されます
   - 今は **Developing（開発用）** チャンネルを使用します

### 2. LIFF（Mini App）をチャンネルに追加する

1. **LIFFアプリの追加**
   - 作成したLINE MINI App チャンネルの「**Web app settings**」または「**LIFFタブ**」に移動
   - 「Add」をクリック

2. **LIFF設定**
   - **LIFF app name**: `鍼灸院予約システム`
   - **Size**: `Full` （全画面表示）
   - **Endpoint URL**: `https://xxx.ngrok.io` （後述のHTTPS URLを設定）
   - **Scope**: `profile` と `openid` を選択
   - 必要に応じて「Scan QR」なども設定

3. **LIFF ID の取得**
   - 追加すると **LIFF ID** が発行されます（`liff-xxxxxxxxx` の形式）
   - この LIFF ID をメモしておきます

### 3. ローカル開発環境をHTTPS対応にする

**LIFF初期化にはHTTPSでのアクセスが必須です。**

1. **ngrok を使用する方法（推奨）**
   ```bash
   # ngrok をインストール（未インストールの場合）
   # macOS: brew install ngrok
   # または https://ngrok.com/ からダウンロード
   
   # ローカルサーバーをHTTPS化
   ngrok http 3000
   ```
   
   - 実行すると `https://xxx.ngrok.io` のような一時的なパブリックHTTPS URLが取得できます
   - このURLをLIFFの Endpoint URL に設定します

2. **localtunnel を使用する方法**
   ```bash
   # localtunnel をインストール
   npm install -g localtunnel
   
   # HTTPS URLを取得
   lt --port 3000
   ```

### 4. フロントエンド（React + LIFF）へLIFF SDKの組み込みとLIFF初期化

1. **LIFF SDK を読み込む**
   
   CDN経由で読み込む場合（`frontend/public/index.html`）：
   ```html
   <script src="https://static.line-scdn.net/liff/edge/2/sdk.js"></script>
   ```
   
   または、npm でインストール：
   ```bash
   cd frontend
   npm install @line/liff
   ```

2. **LIFF 初期化コードをReactアプリに記述**
   
   `frontend/src/config/liff.ts` を更新：
   ```typescript
   // LIFF 初期化
   liff.init({ liffId: '取得したLIFF_ID' }).then(() => {
     // LIFF 使用可能
     console.log('LIFF initialized successfully');
   }).catch(err => {
     console.error('LIFF initialization failed:', err.code, err.message);
   });
   ```

3. **ID トークンやプロフィールの取得**
   ```typescript
   const idToken = liff.getIDToken();
   const profile = await liff.getProfile();
   // これらをバックエンドへ送信してユーザー認証に利用
   ```

### 5. 環境変数の設定

#### 5.1 バックエンド環境変数

`.env` ファイルを作成（または既存のものを編集）：

```bash
# LINE API 設定（LINE MINI App チャンネルから取得）
LINE_CHANNEL_ACCESS_TOKEN=your_channel_access_token_here
LINE_CHANNEL_SECRET=your_channel_secret_here

# データベース設定
DATABASE_URL=postgresql://postgres:postgres@db:5432/acupuncture_booking

# Redis設定
REDIS_URL=redis://redis:6379/0

# Django設定
DEBUG=1
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1,xxx.ngrok.io

# CORS設定（ngrok URLを追加）
CORS_ALLOWED_ORIGINS=http://localhost:3000,https://xxx.ngrok.io
```

#### 5.2 フロントエンド環境変数

`frontend/.env` ファイルを作成：

```bash
# API設定（ngrok使用時はHTTPS URLに変更）
REACT_APP_API_URL=https://xxx-api.ngrok.io

# LIFF設定（取得したLIFF IDを設定）
REACT_APP_LIFF_ID=liff-xxxxxxxxx

# 環境設定
REACT_APP_ENV=development
```

### 6. Endpoint URL をLINE Developers Consoleに設定

1. **LIFF設定の更新**
   - LINE Developers Console の LIFF 設定画面に戻る
   - **Endpoint URL** に ngrok で取得したHTTPS URL（例：`https://xxx.ngrok.io`）を設定
   - 「Update」をクリック

2. **アクセス制限（オプション）**
   - Developing ルート用に設定
   - 必要に応じて Basic認証も使用可能

### 7. 実機からLIFFアプリを起動して動作確認

1. **LINEアプリでLIFFを開く**
   - LINEアプリを開く
   - 友だち追加 → LINE公式アカウントのQRコード経由
   - または、LIFF URL（`https://liff.line.me/your-liff-id`）をLINEのトークに送信してタップ

2. **動作確認**
   - 正常に `liff.init()` → ログイン or トークン取得 → フロント画面表示 が行われれば成功

## 流れをおさらい（チェックリスト）

| ステップ | 実施内容 | 完了 |
|---------|---------|------|
| ① | LINE MINI App チャンネルを作成（Developing） | ☐ |
| ② | LIFFアプリを追加 → LIFF ID取得 | ☐ |
| ③ | ローカルを HTTPS 対応（ngrokなど） | ☐ |
| ④ | Reactアプリに LIFF SDK を組み込み、liff.init() 実装 | ☐ |
| ⑤ | Endpoint URL に HTTPS ローカルURLを設定 | ☐ |
| ⑥ | 実機LINEアプリから起動・動作確認 | ☐ |

## システムセットアップと初期データ作成

### システムの起動

```bash
# クイックセットアップスクリプトを実行
./quick_demo_setup.sh

# または手動で実行
docker-compose up -d
docker-compose exec backend python manage.py migrate
docker-compose exec backend python setup_demo_data.py
```

### 作成されるデモデータ

- **サービス**: 5種類（鍼灸治療、美容鍼、マッサージ、カッピング、コンビネーション）
- **スタッフ**: 3名（田中美咲、佐藤健太郎、山田花子）
- **営業時間**: 平日9:00-18:00、土曜9:00-16:00（昼休み12:00-13:00）
- **デモユーザー**: 2名
- **サンプル予約**: 3件

### システム確認

1. **バックエンドAPI確認**:
   ```bash
   curl http://localhost:8000/api/v1/services/
   curl http://localhost:8000/api/v1/staff/
   ```

2. **フロントエンド確認**:
   - ブラウザで `http://localhost:3000` にアクセス
   - ngrok使用時は `https://xxx.ngrok.io` にアクセス

3. **管理画面確認**:
   - `http://localhost:8000/admin/` にアクセス

## LINE認証の動作確認

### スマートフォンでの確認

1. **LINEアプリでLIFFを開く**:
   - LINE Developers Console の LIFF 設定画面で「View LIFF app」をクリック
   - または、LIFF URL（`https://liff.line.me/your-liff-id`）をLINEのトークに送信してタップ

2. **認証フローの確認**:
   - LIFF アプリが開く
   - 自動的にLINE認証が実行される
   - ユーザー情報（表示名、プロフィール画像）が取得される

3. **予約フローの確認**:
   - ログイン後、サービス選択画面が表示される
   - サービスを選択 → スタッフ選択（オプション） → 日時選択 → 予約確認 → 予約完了

### PCブラウザでの確認（開発用）

1. **ブラウザで直接アクセス**:
   ```
   https://xxx.ngrok.io
   ```

2. **開発者ツールでモバイル表示に切り替え**:
   - F12 で開発者ツールを開く
   - デバイスツールバーをクリック（Ctrl+Shift+M）
   - iPhone や Android の表示に切り替え

## API エンドポイントの確認

### 基本的なAPI確認

```bash
# サービス一覧
curl https://xxx-api.ngrok.io/api/v1/services/

# スタッフ一覧
curl https://xxx-api.ngrok.io/api/v1/staff/

# 空き状況確認
curl "https://xxx-api.ngrok.io/api/v1/bookings/availability-matrix/?service_id=1&start_date=2025-01-20&end_date=2025-01-21"

# OpenAPI ドキュメント
curl https://xxx-api.ngrok.io/api/schema/
```

### 認証が必要なAPI確認

```bash
# LINE認証
curl -X POST https://xxx-api.ngrok.io/api/v1/auth/line-login/ \
  -H "Content-Type: application/json" \
  -d '{"access_token": "line_access_token_from_liff"}'

# 認証後のユーザー情報取得
curl https://xxx-api.ngrok.io/api/v1/auth/me/ \
  -H "Authorization: Bearer your_jwt_token_here"
```

## トラブルシューティング

### よくある問題

#### LIFF アプリが開かない
- **原因**: LIFF ID が正しく設定されていない、またはEndpoint URLが間違っている
- **解決**: 
  - `frontend/.env` の `REACT_APP_LIFF_ID` を確認
  - LINE Developers Console でEndpoint URLがngrok URLに設定されているか確認

#### HTTPS接続エラー
- **原因**: ngrok が停止している、またはURL が変更された
- **解決**:
  - ngrok を再起動: `ngrok http 3000`
  - 新しいURLをLIFF設定と環境変数に反映

#### LINE認証が失敗する
- **原因**: チャンネル設定が正しくない、またはスコープ設定の問題
- **解決**: 
  - LINE MINI App チャンネルの設定を確認
  - LIFF のスコープに `profile` と `openid` が含まれているか確認

#### CORS エラー
- **原因**: バックエンドのCORS設定にngrok URLが含まれていない
- **解決**:
  - `.env` の `CORS_ALLOWED_ORIGINS` にngrok URLを追加
  - `ALLOWED_HOSTS` にもngrok のドメインを追加

### ログの確認

```bash
# バックエンドログ（LINE認証関連のエラーを確認）
docker-compose logs backend | grep -i line

# フロントエンドログ（LIFF関連のエラーを確認）
docker-compose logs frontend | grep -i liff

# 全体のログ
docker-compose logs
```

## 本番環境への準備

### セキュリティ設定

本番環境では以下の設定を変更してください：

```bash
# Django設定
DEBUG=0
SECRET_KEY=production-secret-key-here
ALLOWED_HOSTS=your-domain.com

# HTTPS設定
SECURE_SSL_REDIRECT=1
SECURE_HSTS_SECONDS=31536000

# CORS設定
CORS_ALLOWED_ORIGINS=https://your-domain.com
```

### LIFF設定の更新

本番環境では LIFF の Endpoint URL を本番ドメインに変更：
- **Endpoint URL**: `https://your-domain.com`

### LINE MINI App の公開

1. **Review チャンネルでテスト**
   - Developing から Review チャンネルに移行
   - 内部テストを実施

2. **Published チャンネルで本番公開**
   - Review テスト完了後、Published チャンネルに移行
   - 一般ユーザーが利用可能になります

## 8. 動作確認チェックリスト

### ✅ 基本機能
- [ ] システムが正常に起動する
- [ ] 管理画面にアクセスできる
- [ ] API エンドポイントが応答する
- [ ] フロントエンドが表示される

### ✅ LINE認証
- [ ] LIFF アプリが開く
- [ ] LINE認証が成功する
- [ ] ユーザー情報が取得できる
- [ ] ログアウトが正常に動作する

### ✅ 予約機能
- [ ] サービス一覧が表示される
- [ ] スタッフ選択ができる
- [ ] 空き状況が正しく表示される
- [ ] 予約作成が成功する
- [ ] 予約確認画面が表示される

### ✅ データ管理
- [ ] 予約データが正しく保存される
- [ ] 管理画面で予約を確認できる
- [ ] スタッフスケジュールが反映される

---

このガイドに従って設定を行うことで、実際のLINEアカウントを使った完全な動作確認が可能になります。問題が発生した場合は、トラブルシューティングセクションを参照してください。