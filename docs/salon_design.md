# サロン機能設計メモ

## 1. モデル構成
### Salon
- `name`: サロン名
- `timezone`: 任意（今後の拡張を見据えて）
- `contact_email`, `contact_phone` 等を必要に応じて追加
- 予約やスタッフと紐付ける基本単位

### Staff
- `salon`: `ForeignKey(Salon)` で 1:1 所属
- 既存の `role` フィールド（`admin` / `staff`）はサロン内ロールとして扱う
- Staff ごとの `WorkingHours` や `StaffScheduleException` は現行通り `Staff` 所有

### TimeSlotSettings
- `salon`: `ForeignKey(Salon)` に変更
- サロン全体の営業時間・スロット幅を定義
- Staff や例外スケジュールはこの枠内で運用する
  - Staffごとの柔軟な勤務時間や臨時対応を残せるよう、`WorkingHours` や `StaffScheduleException` は引き続き `Staff` 所有とする。サロンの営業時間を超えないかは、保存時バリデーションや運用ロジックで吸収する方針
  - `TimeSlotSettings` も `effective_from`（適用開始日）を持ち、変更日前後の設定をバージョン管理する

### Booking
- `salon`: `ForeignKey(Salon)` を追加
- 新規予約作成時に `staff.salon` を自動セットし一貫性を保つ
- **テスト**: マイグレーション後に予約・スタッフ・タイムスロットが正しくサロンに紐付いているか、API でサロン外のデータにアクセスできないかを確認

## 2. 権限・認証
- Staff の `role` をサロン内ロールとして扱う（`admin` は当該サロンの管理権限を持つ）
- 権限チェック時に `request.user.staff_profile.salon` を参照し、サロンに紐づく操作のみ許可
- スタッフ向け API は基本的に `/api/v1/salons/<salon_id>/...` の形で提供し、URL 上の `salon_id` とログインスタッフの所属サロンが一致するか検証
- **テスト**: サロン外リソースにアクセスできないこと、サロン内ロールによる権限制御が正しく機能することを API レベルで確認

## 3. フロントエンド
- スタッフログイン後、`staff.salon` を取得し対応する管理画面（例: `/salons/<salon_id>/staff/dashboard`）にリダイレクト
- 認証コンテキストにサロン情報を保持し、API リクエスト時にサロン ID を含める
- **テスト**: フロントエンドのスタッフログインフローとサロンコンテキスト伝播が正しく動作するか確認（必要に応じて E2E やコンポーネントテスト）

## 4. バリデーション
- `WorkingHours` / `StaffScheduleException` の時間帯が `TimeSlotSettings`（サロン営業時間）の範囲内に収まるようにモデルバリデーションまたは保存時にチェック
- `WorkingHours` も `effective_from` を持たせ、サロンが営業時間を将来変更した際に新しいテンプレートを生成し直す（詳細は7.を参照）

## 5. データ生成 / テスト
- `setup_demo_data.py` でサロンを作成し、スタッフ・予約・タイムスロットをサロン紐付けで作成
- テストケースもサロンに紐付いたデータを作り、サロン外のリソースにアクセスできないことを確認する

## 6. 実装順序
1. Salon モデル追加と初期データ移行
2. Staff, TimeSlotSettings, Booking へ `salon` 追加（マイグレーション）
3. 権限チェックと URL 構成の見直し（サロン単位のパス採用）
4. フロントエンドでサロンコンテキストを扱えるようにする
5. データ生成スクリプトとテスト更新

## 7. 営業時間変更時の想定フロー
1. サロン管理画面で「新しい営業時間」を作成し、`effective_from`（例: 来週月曜日）を設定
2. サロンの新設定に基づき、全スタッフの `WorkingHours` を新しい適用開始日に合わせて生成（テンプレート更新）
   - 手動調整を行いたいスタッフは、更新前に個別の `WorkingHours` を編集するか、生成後に微調整可能
3. `WorkingHours` 生成後、既存予約や `StaffScheduleException` が新しい営業時間外になっていないか整合性チェックを実施
4. 問題があればアラートを表示し、必要に応じて予約変更や例外追加などを促す
5. スケジュール調整が完了したら、新しい `TimeSlotSettings`/`WorkingHours` を有効化し運用開始
