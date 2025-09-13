# 鍼灸院予約システム - LINE MINI App

LINEアプリ内で動作する鍼灸院の予約管理システムです。LINE MINI App（LIFF）として実装されており、LINEユーザーが簡単に予約を取ることができます。

## 🚀 クイックスタート

### 1. 基本環境のセットアップ

```bash
# リポジトリをクローン
git clone <repository-url>
cd acupuncture-booking-system

# デモ環境を起動
./quick_demo_setup.sh
```

### 2. LINE MINI App として動作確認

LINE MINI App として実際のLINEアプリで動作確認するには：

1. **LINE_SETUP_GUIDE.md** を参照してLINE MINI App チャンネルを作成
2. **ngrok** でHTTPS環境を構築
3. **LIFF設定** を完了
4. **LINEアプリ** で動作確認

詳細な手順は [LINE_SETUP_GUIDE.md](LINE_SETUP_GUIDE.md) を参照してください。

## 📱 機能

- **LINE認証**: LINEアカウントでの自動ログイン
- **サービス選択**: 鍼灸治療、美容鍼、マッサージなど
- **スタッフ選択**: 専門スタッフの指定（オプション）
- **日時選択**: リアルタイムの空き状況確認
- **予約管理**: 予約の確認・変更・キャンセル

## 🛠️ 技術スタック

- **フロントエンド**: React + TypeScript + LIFF SDK
- **バックエンド**: Django + Django REST Framework
- **データベース**: PostgreSQL
- **キャッシュ**: Redis
- **コンテナ**: Docker + Docker Compose

## 📋 動作確認

システムの動作確認は [DEMO_CHECKLIST.md](DEMO_CHECKLIST.md) のチェックリストを使用してください。

## 🔧 開発環境

### ローカル開発

```bash
# 開発環境起動
docker-compose up -d

# ログ確認
docker-compose logs -f

# 停止
docker-compose down
```

### テスト実行

```bash
# バックエンドテスト
docker-compose exec backend python manage.py test

# 統合テスト
./run_phase1_tests.sh
```

## 📚 ドキュメント

- [LINE_SETUP_GUIDE.md](LINE_SETUP_GUIDE.md) - LINE MINI App セットアップガイド
- [DEMO_CHECKLIST.md](DEMO_CHECKLIST.md) - 動作確認チェックリスト
- [TESTING.md](TESTING.md) - テスト実行ガイド

## 🏥 デモデータ

セットアップ時に以下のデモデータが作成されます：

### サービス
- 鍼灸治療（標準コース）- 60分 ¥6,000
- 美容鍼 - 90分 ¥8,000
- リラクゼーションマッサージ - 45分 ¥4,500
- カッピング療法 - 30分 ¥3,500
- 鍼灸＋マッサージコンビネーション - 120分 ¥12,000

### スタッフ
- 田中 美咲（マッサージ・カッピング専門）
- 佐藤 健太郎（院長・全サービス対応）
- 山田 花子（鍼灸治療・美容鍼専門）

### 営業時間
- 平日: 9:00-18:00
- 土曜: 9:00-16:00
- 昼休み: 12:00-13:00
- 日曜・祝日: 休診

## 🚀 本番環境への展開

本番環境への展開時は以下を確認してください：

1. **環境変数の設定**（DEBUG=0、本番用SECRET_KEY等）
2. **HTTPS設定**（SSL証明書、セキュリティヘッダー）
3. **LIFF設定の更新**（本番ドメインへの変更）
4. **LINE MINI App の公開**（Review → Published チャンネル）

## 📄 ライセンス

このプロジェクトは MIT ライセンスの下で公開されています。

## 🤝 コントリビューション

プルリクエストやイシューの報告を歓迎します。開発に参加する場合は、まず Issue を作成して議論してください。