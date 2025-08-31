# 設計書

## 概要

LINEミニアプリをフロントエンドとし、Node.js/Express バックエンドAPIを使用した鍼灸院サロン予約管理システム。LINE Messaging APIとLIFF（LINE Front-end Framework）を活用してシームレスな予約体験を提供する。

## アーキテクチャ

### システム構成

```mermaid
graph TB
    A[LINE App] --> B[LIFF Mini App]
    B --> C[Frontend React App]
    C --> D[Backend API Server]
    D --> E[Database PostgreSQL]
    D --> F[LINE Messaging API]
    D --> G[Scheduler Service]
    
    subgraph "External Services"
        F
    end
    
    subgraph "Application Layer"
        C
        D
    end
    
    subgraph "Data Layer"
        E
    end
```

### 技術スタック

**フロントエンド:**
- React.js with TypeScript
- LIFF SDK v2
- Headless UI + Tailwind CSS for UI components
- React Router for navigation
- Oval for API client generation

**バックエンド:**
- Django REST Framework
- Python 3.11+
- Django ORM
- drf-spectacular for OpenAPI schema generation
- Celery for background tasks (scheduling)

**データベース:**
- PostgreSQL (Railway/Supabase free tier)

**外部サービス:**
- LINE Messaging API
- LINE Login API

**バックグラウンドサービス:**
- Celery (タスクキュー) + Redis (ブローカー)
- Celery Beat (定期実行スケジューラー)

**デプロイメント:**
- Frontend: Vercel (free tier)
- Backend: Railway (free tier) or Render (free tier)
- Database: Railway PostgreSQL or Supabase (free tier)
- Redis: Railway Redis or Upstash (free tier)
- Background Tasks: Celery (同一コンテナまたは別コンテナ)

## コンポーネントとインターフェース

### フロントエンドコンポーネント

#### 1. 顧客向けコンポーネント
- `ServiceMenu`: 施術メニュー表示・選択
- `StaffSelector`: サービス対応可能スタッフ選択（オプション）
- `AvailabilityMatrix`: 日付×時間のマトリックス形式予約カレンダー
- `TimeSlotGrid`: 30分単位の時間枠グリッド表示
- `BookingConfirmation`: 予約確認・詳細入力フォーム
- `MyBookings`: 予約一覧・管理画面
- `UserProfile`: 顧客情報管理

#### 2. スタッフ向けコンポーネント
- `AdminDashboard`: 管理画面ダッシュボード
- `BookingManagement`: 予約管理画面
- `CustomerList`: 顧客一覧・検索
- `CustomerForm`: 新規顧客登録（電話・来店用）
- `PhoneBookingForm`: 電話予約作成フォーム
- `ScheduleSettings`: 営業時間・休憩時間設定
- `StaffScheduleManager`: スタッフ個別スケジュール管理
- `ScheduleExceptionForm`: スケジュール例外登録フォーム
- `StaffServiceManager`: スタッフ対応サービス管理
- `ServiceStaffSelector`: サービス選択時の対応スタッフ表示

#### 3. 共通コンポーネント
- `Header`: ナビゲーションヘッダー
- `LoadingSpinner`: ローディング表示
- `ErrorBoundary`: エラーハンドリング

### バックエンドAPI設計

#### 認証エンドポイント
```
POST /api/v1/auth/line-login/
POST /api/v1/auth/refresh/
POST /api/v1/auth/logout/
```

#### 予約管理エンドポイント
```
GET /api/v1/bookings/ - 予約一覧取得
POST /api/v1/bookings/ - 新規予約作成
PUT /api/v1/bookings/{id}/ - 予約更新
DELETE /api/v1/bookings/{id}/ - 予約キャンセル
GET /api/v1/bookings/availability-matrix/ - 日付×時間マトリックス形式の空き状況取得
GET /api/v1/bookings/available-staff/ - 指定サービス・時間で対応可能スタッフ取得
GET /api/v1/bookings/time-slots/ - 指定期間の30分単位時間枠一覧取得
```

#### 顧客管理エンドポイント
```
GET /api/v1/customers/ - 顧客一覧
GET /api/v1/customers/{id}/ - 顧客詳細
POST /api/v1/customers/ - 新規顧客登録（電話・来店用）
PUT /api/v1/customers/{id}/ - 顧客情報更新
GET /api/v1/customers/search/ - 顧客検索（電話番号・名前）
```

#### サービス管理エンドポイント
```
GET /api/v1/services/ - サービス一覧
POST /api/v1/services/ - サービス作成
PUT /api/v1/services/{id}/ - サービス更新
DELETE /api/v1/services/{id}/ - サービス削除
```

#### スタッフ管理エンドポイント
```
GET /api/v1/staff/ - スタッフ一覧
POST /api/v1/staff/ - スタッフ作成
PUT /api/v1/staff/{id}/ - スタッフ更新
DELETE /api/v1/staff/{id}/ - スタッフ削除
GET /api/v1/staff/{id}/working-hours/ - スタッフ勤務時間取得
PUT /api/v1/staff/{id}/working-hours/ - スタッフ勤務時間更新
GET /api/v1/staff/{id}/schedule-exceptions/ - スタッフスケジュール例外取得
POST /api/v1/staff/{id}/schedule-exceptions/ - スケジュール例外作成
PUT /api/v1/staff/schedule-exceptions/{id}/ - スケジュール例外更新
DELETE /api/v1/staff/schedule-exceptions/{id}/ - スケジュール例外削除
GET /api/v1/staff/{id}/availability/ - 指定期間の空き時間取得
GET /api/v1/staff/{id}/services/ - スタッフ対応可能サービス一覧
POST /api/v1/staff/{id}/services/ - スタッフにサービス追加
DELETE /api/v1/staff/{id}/services/{service_id}/ - スタッフからサービス削除
```

#### 通知エンドポイント
```
POST /api/v1/notifications/send-reminder/
POST /api/v1/notifications/send-confirmation/
```

### OpenAPI スキーマ生成
- drf-spectacular を使用してOpenAPIスキーマを自動生成
- フロントエンドでOvalを使用してTypeScript APIクライアントを生成
- スキーマエンドポイント: `/api/schema/`
- Swagger UI: `/api/docs/`

## データモデル

### システム設定

#### TimeSlotSettings（時間枠設定）
```python
class TimeSlotSettings(models.Model):
    """時間枠の設定（30分単位など）"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    slot_duration_minutes = models.IntegerField(default=30)  # 時間枠の単位（分）
    business_start_time = models.TimeField(default=time(9, 0))  # 営業開始時間
    business_end_time = models.TimeField(default=time(18, 0))  # 営業終了時間
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "時間枠設定"
        verbose_name_plural = "時間枠設定"
```

### Django Models

#### User（顧客）
```python
class User(models.Model):
    REGISTRATION_SOURCE_CHOICES = [
        ('line', 'LINE'),
        ('phone', '電話'),
        ('walk_in', '来店'),
        ('staff', 'スタッフ登録'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    line_user_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    display_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    registration_source = models.CharField(max_length=20, choices=REGISTRATION_SOURCE_CHOICES, default='line')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(line_user_id__isnull=False) | models.Q(phone__isnull=False),
                name='user_must_have_line_or_phone'
            )
        ]
```

#### Booking（予約）
```python
class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]
    
    BOOKING_SOURCE_CHOICES = [
        ('line', 'LINEミニアプリ'),
        ('phone', '電話予約'),
        ('walk_in', '来店予約'),
        ('staff', 'スタッフ代理予約'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    service = models.ForeignKey('Service', on_delete=models.CASCADE, related_name='bookings')
    staff = models.ForeignKey('Staff', on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    booking_source = models.CharField(max_length=20, choices=BOOKING_SOURCE_CHOICES, default='line')
    
    # 予約時の価格・サービス情報を保存（価格変更の影響を受けないように）
    service_name_at_booking = models.CharField(max_length=100)  # 予約時のサービス名
    service_price_at_booking = models.DecimalField(max_digits=10, decimal_places=2)  # 予約時の価格
    service_duration_at_booking = models.IntegerField()  # 予約時の施術時間（分）
    
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey('Staff', on_delete=models.SET_NULL, null=True, blank=True, related_name='created_bookings')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        # 新規作成時に予約時の価格・サービス情報を保存
        if not self.pk and self.service:
            self.service_name_at_booking = self.service.name
            self.service_price_at_booking = self.service.price
            self.service_duration_at_booking = self.service.duration
            
        # 終了時間の自動計算
        if self.start_time and not self.end_time:
            duration = self.service_duration_at_booking if self.service_duration_at_booking else self.service.duration
            self.end_time = self.start_time + timedelta(minutes=duration)
            
        super().save(*args, **kwargs)
```

#### Service（サービス）
```python
class Service(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)
    description = models.TextField()
    duration = models.IntegerField()  # minutes
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### Staff（スタッフ）
```python
class Staff(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('staff', 'Staff'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='staff')
    is_active = models.BooleanField(default=True)
    services = models.ManyToManyField('Service', through='StaffService', related_name='staff_members')
```

#### StaffService（スタッフ-サービス関連）
```python
class StaffService(models.Model):
    """スタッフが提供可能なサービスの関連テーブル"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    service = models.ForeignKey('Service', on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    skill_level = models.IntegerField(default=1, choices=[(i, i) for i in range(1, 6)])  # 1-5のスキルレベル
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['staff', 'service']
```

#### WorkingHours（営業時間）
```python
class WorkingHours(models.Model):
    SCHEDULE_TYPE_CHOICES = [
        ('work', '勤務時間'),
        ('break', '休憩時間'),
        ('unavailable', '不在時間'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='working_hours', null=True, blank=True)
    day_of_week = models.IntegerField(choices=[(i, i) for i in range(7)])  # 0-6 (Sunday-Saturday)
    start_time = models.TimeField()
    end_time = models.TimeField()
    schedule_type = models.CharField(max_length=20, choices=SCHEDULE_TYPE_CHOICES, default='work')
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['day_of_week', 'start_time']
```

#### StaffScheduleException（スタッフスケジュール例外）
```python
class StaffScheduleException(models.Model):
    """特定日のスケジュール例外（休暇、臨時休憩など）"""
    EXCEPTION_TYPE_CHOICES = [
        ('holiday', '休暇'),
        ('break', '臨時休憩'),
        ('unavailable', '不在'),
        ('extended_hours', '延長勤務'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='schedule_exceptions')
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    exception_type = models.CharField(max_length=20, choices=EXCEPTION_TYPE_CHOICES)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['staff', 'date', 'start_time', 'end_time']
```

### データモデル例

#### 45分サービスの15:00予約の場合

**Service レコード例:**
```python
Service(
    id="550e8400-e29b-41d4-a716-446655440000",
    name="鍼灸治療（標準コース）",
    description="肩こり・腰痛改善の鍼灸治療",
    duration=45,  # 45分
    price=5000.00,
    is_active=True
)
```

**Booking レコード例:**
```python
Booking(
    id="550e8400-e29b-41d4-a716-446655440001",
    user_id="550e8400-e29b-41d4-a716-446655440002",
    service_id="550e8400-e29b-41d4-a716-446655440000",
    staff_id="550e8400-e29b-41d4-a716-446655440003",
    start_time=datetime(2025, 8, 25, 15, 0, 0),  # 2025-08-25 15:00:00
    end_time=datetime(2025, 8, 25, 15, 45, 0),   # 2025-08-25 15:45:00 (自動計算)
    status='confirmed',
    service_name_at_booking="鍼灸治療（標準コース）",  # 予約時のサービス名
    service_price_at_booking=4500.00,  # 予約時の価格（4500円で固定）
    service_duration_at_booking=45,    # 予約時の施術時間
    notes="初回来院、肩こりの症状"
)
```

#### 予約時間の計算ロジック
```python
# Django モデルの save メソッドで自動計算
def save(self, *args, **kwargs):
    if self.service and self.start_time and not self.end_time:
        self.end_time = self.start_time + timedelta(minutes=self.service.duration)
    super().save(*args, **kwargs)
```

#### スタッフの休憩時間設定例
```python
# 田中スタッフの月曜日の勤務時間と休憩時間を設定
staff = Staff.objects.get(name="田中")

# 勤務時間: 9:00-18:00
WorkingHours.objects.create(
    staff=staff,
    day_of_week=0,  # 月曜日
    start_time=time(9, 0),
    end_time=time(18, 0),
    schedule_type='work'
)

# 休憩時間: 13:00-15:00
WorkingHours.objects.create(
    staff=staff,
    day_of_week=0,  # 月曜日
    start_time=time(13, 0),
    end_time=time(15, 0),
    schedule_type='break'
)

# 予約可能時間は 9:00-13:00 と 15:00-18:00 になる
```

#### スタッフのサービス対応設定例
```python
# サービスA, B, C, D, E を作成
service_a = Service.objects.create(name="鍼治療", duration=60, price=6000)
service_b = Service.objects.create(name="灸治療", duration=45, price=5000)
service_c = Service.objects.create(name="マッサージ", duration=30, price=3000)
service_d = Service.objects.create(name="美容鍼", duration=90, price=8000)
service_e = Service.objects.create(name="カッピング", duration=40, price=4000)

# 田中スタッフはサービスCとEのみ対応可能に設定
staff_tanaka = Staff.objects.get(name="田中")

StaffService.objects.create(staff=staff_tanaka, service=service_c, skill_level=4)  # マッサージ
StaffService.objects.create(staff=staff_tanaka, service=service_e, skill_level=3)  # カッピング

# 佐藤スタッフは全サービス対応可能
staff_sato = Staff.objects.get(name="佐藤")
for service in [service_a, service_b, service_c, service_d, service_e]:
    StaffService.objects.create(staff=staff_sato, service=service, skill_level=5)

# マッサージ予約時に対応可能スタッフを検索
available_staff = get_available_staff_for_service(
    service_c, 
    datetime(2025, 8, 25, 15, 0, 0),
    datetime(2025, 8, 25, 15, 30, 0)
)
# 結果: 田中スタッフと佐藤スタッフが返される（時間が空いていれば）
```

#### 価格変更時の予約への影響例
```python
# 1. 顧客Aがサービス4500円で予約
service_a = Service.objects.get(name="鍼灸治療")
service_a.price = 4500.00
service_a.save()

booking = Booking.objects.create(
    user=customer_a,
    service=service_a,
    start_time=datetime(2025, 8, 25, 15, 0, 0),
    # save()メソッドで自動的に以下が設定される:
    # service_price_at_booking=4500.00
    # service_name_at_booking="鍼灸治療"
    # service_duration_at_booking=60
)

# 2. その後、サービス価格を5000円に変更
service_a.price = 5000.00
service_a.save()

# 3. 既存予約の価格は4500円のまま保持される
print(booking.service_price_at_booking)  # 4500.00 (変更されない)
print(booking.service.price)             # 5000.00 (現在の価格)

# 4. 新規予約は新しい価格5000円で作成される
new_booking = Booking.objects.create(
    user=customer_b,
    service=service_a,
    start_time=datetime(2025, 8, 26, 15, 0, 0),
    # service_price_at_booking=5000.00 (新価格で保存)
)
```

#### 電話予約の例
```python
# 1. 電話で予約を受けた顧客を検索または新規作成
customer = User.objects.create(
    display_name="田中太郎",
    phone="090-1234-5678",
    registration_source='phone'
)

# 2. スタッフが代理で予約を作成
booking = Booking.objects.create(
    user=customer,
    service=service,
    staff=staff,
    start_time=datetime(2025, 8, 25, 15, 0, 0),
    booking_source='phone',
    created_by=staff_member,  # 予約を作成したスタッフ
    notes="電話予約、初回来院"
)
```

#### 時間枠管理とマトリックス表示のロジック

##### 時間枠生成ロジック
```python
def generate_time_slots(date, slot_duration_minutes=30):
    """指定日の時間枠一覧を生成"""
    settings = TimeSlotSettings.objects.filter(is_active=True).first()
    if not settings:
        settings = TimeSlotSettings()  # デフォルト値使用
    
    slots = []
    current_time = datetime.combine(date, settings.business_start_time)
    end_time = datetime.combine(date, settings.business_end_time)
    
    while current_time < end_time:
        slots.append({
            'start_time': current_time.time(),
            'end_time': (current_time + timedelta(minutes=settings.slot_duration_minutes)).time(),
            'datetime_start': current_time,
            'datetime_end': current_time + timedelta(minutes=settings.slot_duration_minutes)
        })
        current_time += timedelta(minutes=settings.slot_duration_minutes)
    
    return slots

def get_required_time_slots(start_datetime, service_duration_minutes, slot_duration_minutes=30):
    """サービス所要時間に必要な時間枠数を計算"""
    import math
    required_slots = math.ceil(service_duration_minutes / slot_duration_minutes)
    
    slots = []
    current_time = start_datetime
    
    for i in range(required_slots):
        slot_end = current_time + timedelta(minutes=slot_duration_minutes)
        slots.append({
            'start_time': current_time,
            'end_time': slot_end
        })
        current_time = slot_end
    
    return slots

# 使用例：45分サービスを9:30に予約する場合
service_duration = 45  # 45分
start_time = datetime(2025, 8, 25, 9, 30, 0)  # 9:30
required_slots = get_required_time_slots(start_time, service_duration, 30)

# 結果:
# [
#   {'start_time': 2025-08-25 09:30:00, 'end_time': 2025-08-25 10:00:00},
#   {'start_time': 2025-08-25 10:00:00, 'end_time': 2025-08-25 10:30:00}
# ]
```

##### 空き状況マトリックス生成
```python
def get_availability_matrix(service_id, start_date, end_date, staff_id=None):
    """日付×時間のマトリックス形式で空き状況を取得"""
    service = Service.objects.get(id=service_id)
    
    # 対応可能スタッフを取得
    if staff_id:
        staff_list = [Staff.objects.get(id=staff_id)]
    else:
        staff_list = Staff.objects.filter(
            staffservice__service=service,
            staffservice__is_active=True,
            is_active=True
        ).distinct()
    
    matrix = {}
    current_date = start_date
    
    while current_date <= end_date:
        # その日の時間枠を生成
        time_slots = generate_time_slots(current_date)
        matrix[current_date.isoformat()] = {}
        
        for slot in time_slots:
            slot_datetime = datetime.combine(current_date, slot['start_time'])
            
            # このスロットから始まるサービス予約が可能かチェック
            is_available = False
            available_staff = []
            
            for staff in staff_list:
                if can_book_service_at_time(staff, service, slot_datetime):
                    is_available = True
                    available_staff.append({
                        'id': str(staff.id),
                        'name': staff.name
                    })
            
            matrix[current_date.isoformat()][slot['start_time'].strftime('%H:%M')] = {
                'available': is_available,
                'staff': available_staff,
                'slot_start': slot['start_time'].strftime('%H:%M'),
                'slot_end': slot['end_time'].strftime('%H:%M')
            }
        
        current_date += timedelta(days=1)
    
    return matrix

def can_book_service_at_time(staff, service, start_datetime):
    """指定時間からサービス予約が可能かチェック（複数時間枠考慮）"""
    required_slots = get_required_time_slots(
        start_datetime, 
        service.duration, 
        30  # 30分単位
    )
    
    # 必要な全ての時間枠が空いているかチェック
    for slot in required_slots:
        if not is_staff_available(staff, service, slot['start_time'], slot['end_time']):
            return False
    
    return True
```

#### 空き時間チェックのクエリ例
```python
def is_staff_available(staff, service, start_datetime, end_datetime):
    """スタッフが指定時間・サービスで予約可能かチェック"""
    date = start_datetime.date()
    start_time = start_datetime.time()
    end_time = end_datetime.time()
    day_of_week = start_datetime.weekday()
    
    # 1. スタッフがそのサービスを提供可能かチェック
    can_provide_service = StaffService.objects.filter(
        staff=staff,
        service=service,
        is_active=True
    ).exists()
    
    if not can_provide_service:
        return False
    
    # 2. 既存予約との重複チェック
    conflicting_bookings = Booking.objects.filter(
        staff=staff,
        start_time__lt=end_datetime,
        end_time__gt=start_datetime,
        status='confirmed'
    ).exists()
    
    # 3. 勤務時間内かチェック
    work_hours = WorkingHours.objects.filter(
        staff=staff,
        day_of_week=day_of_week,
        schedule_type='work',
        is_active=True
    )
    
    is_within_work_hours = any(
        wh.start_time <= start_time and end_time <= wh.end_time
        for wh in work_hours
    )
    
    # 4. 休憩時間と重複していないかチェック
    break_times = WorkingHours.objects.filter(
        staff=staff,
        day_of_week=day_of_week,
        schedule_type='break',
        is_active=True
    )
    
    conflicts_with_break = any(
        not (end_time <= bt.start_time or start_time >= bt.end_time)
        for bt in break_times
    )
    
    # 5. 特定日の例外スケジュールチェック
    exceptions = StaffScheduleException.objects.filter(
        staff=staff,
        date=date,
        is_active=True
    )
    
    has_exception_conflict = any(
        exc.exception_type in ['holiday', 'break', 'unavailable'] and
        not (end_time <= exc.start_time or start_time >= exc.end_time)
        for exc in exceptions if exc.start_time and exc.end_time
    )
    
    return (can_provide_service and
            not conflicting_bookings and 
            is_within_work_hours and 
            not conflicts_with_break and 
            not has_exception_conflict)

def get_available_staff_for_service(service, start_datetime, end_datetime):
    """指定サービス・時間で対応可能なスタッフ一覧を取得"""
    available_staff = []
    
    # そのサービスを提供可能なスタッフを取得
    capable_staff = Staff.objects.filter(
        staffservice__service=service,
        staffservice__is_active=True,
        is_active=True
    ).distinct()
    
    for staff in capable_staff:
        if is_staff_available(staff, service, start_datetime, end_datetime):
            available_staff.append(staff)
    
    return available_staff
```

### TypeScript Interfaces (Oval生成)

#### 予約カレンダー関連の型定義
```typescript
// 時間枠の型定義
interface TimeSlot {
  start_time: string;  // "09:30"
  end_time: string;    // "10:00"
  available: boolean;
  staff: StaffInfo[];
}

interface StaffInfo {
  id: string;
  name: string;
}

// 空き状況マトリックスの型定義
interface AvailabilityMatrix {
  [date: string]: {  // "2025-08-25"
    [time: string]: TimeSlot;  // "09:30"
  };
}

// API レスポンス例
interface AvailabilityMatrixResponse {
  service: {
    id: string;
    name: string;
    duration: number;  // 分
  };
  matrix: AvailabilityMatrix;
  slot_duration: number;  // 30分
}

// 使用例のレスポンス構造
const exampleResponse: AvailabilityMatrixResponse = {
  service: {
    id: "550e8400-e29b-41d4-a716-446655440000",
    name: "鍼灸治療（45分）",
    duration: 45
  },
  slot_duration: 30,
  matrix: {
    "2025-08-25": {
      "09:00": { start_time: "09:00", end_time: "09:30", available: true, staff: [...] },
      "09:30": { start_time: "09:30", end_time: "10:00", available: true, staff: [...] },
      "10:00": { start_time: "10:00", end_time: "10:30", available: false, staff: [] },
      "10:30": { start_time: "10:30", end_time: "11:00", available: true, staff: [...] }
    },
    "2025-08-26": {
      // ...
    }
  }
};
```

#### React コンポーネントでの使用例
```typescript
// AvailabilityMatrix コンポーネント
interface AvailabilityMatrixProps {
  serviceId: string;
  startDate: string;
  endDate: string;
  selectedStaffId?: string;
  onTimeSlotSelect: (date: string, time: string, staff?: StaffInfo) => void;
}

const AvailabilityMatrix: React.FC<AvailabilityMatrixProps> = ({
  serviceId,
  startDate,
  endDate,
  selectedStaffId,
  onTimeSlotSelect
}) => {
  const [matrix, setMatrix] = useState<AvailabilityMatrix>({});
  const [service, setService] = useState<Service | null>(null);
  
  // マトリックスデータを取得
  useEffect(() => {
    fetchAvailabilityMatrix(serviceId, startDate, endDate, selectedStaffId)
      .then(response => {
        setMatrix(response.matrix);
        setService(response.service);
      });
  }, [serviceId, startDate, endDate, selectedStaffId]);
  
  const handleSlotClick = (date: string, time: string, slot: TimeSlot) => {
    if (!slot.available) return;
    
    // 45分サービスの場合、9:30クリック時に9:30-10:00, 10:00-10:30の両方をハイライト
    const requiredSlots = calculateRequiredSlots(time, service?.duration || 0);
    
    // 必要な全ての時間枠が空いているかチェック
    const allSlotsAvailable = requiredSlots.every(slotTime => 
      matrix[date]?.[slotTime]?.available
    );
    
    if (allSlotsAvailable) {
      onTimeSlotSelect(date, time, slot.staff[0]);
    }
  };
  
  return (
    <div className="availability-matrix">
      <table>
        <thead>
          <tr>
            <th>時間</th>
            {Object.keys(matrix).map(date => (
              <th key={date}>{formatDate(date)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {generateTimeSlots().map(time => (
            <tr key={time}>
              <td>{time}</td>
              {Object.entries(matrix).map(([date, slots]) => {
                const slot = slots[time];
                return (
                  <td key={`${date}-${time}`}>
                    <button
                      className={`time-slot ${slot?.available ? 'available' : 'unavailable'}`}
                      onClick={() => handleSlotClick(date, time, slot)}
                      disabled={!slot?.available}
                    >
                      {slot?.available ? '○' : '×'}
                    </button>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
```

Ovalが自動生成するその他のTypeScriptインターフェースは、DjangoのシリアライザーとOpenAPIスキーマから生成されます。

## エラーハンドリング

### フロントエンド
- LIFF初期化エラー: ユーザーにLINEアプリでの再開を促す
- API通信エラー: リトライ機能付きエラーメッセージ表示
- 認証エラー: 自動的にLINEログイン画面にリダイレクト

### バックエンド
- データベース接続エラー: 適切なHTTPステータスコードとエラーメッセージ
- LINE API エラー: エラーログ記録と代替処理
- バリデーションエラー: 詳細なエラー情報をフロントエンドに返却

### エラーレスポンス形式
```typescript
interface ErrorResponse {
  error: {
    code: string
    message: string
    details?: any
  }
}
```

## テスト戦略

### 単体テスト
- **フロントエンド**: Jest + React Testing Library
  - コンポーネントの描画テスト
  - ユーザーインタラクションテスト
  - カスタムフックテスト

- **バックエンド**: Django Test Framework + pytest
  - APIエンドポイントテスト（Django REST Framework TestCase）
  - モデルテスト
  - ビジネスロジックテスト
  - シリアライザーテスト

### 統合テスト
- API統合テスト: Django TestCaseを使用したデータベース統合テスト
- LIFF統合テスト: LIFFモックを使用したフロントエンド統合テスト

### E2Eテスト
- Playwright を使用したブラウザ自動化テスト
- 主要な予約フローのテスト
- 管理画面の操作テスト

### テストデータ管理
- Django Fixtures とファクトリーボーイを使用したテストデータ生成
- テスト用データベースの自動セットアップ（Django標準機能）
- テスト実行後のデータクリーンアップ（Django標準機能）

## セキュリティ考慮事項

### 認証・認可
- LINE Login による OAuth 2.0 認証
- Django REST Framework Token Authentication
- Django の Permission システムによるロールベースアクセス制御

### データ保護
- 個人情報の暗号化保存
- HTTPS通信の強制
- SQLインジェクション対策（Django ORM使用）

### API セキュリティ
- Django REST Framework Throttling によるレート制限
- CORS設定の適切な管理（django-cors-headers）
- Django REST Framework Serializer による入力値バリデーション

## パフォーマンス最適化

### フロントエンド
- コンポーネントの遅延読み込み
- 画像の最適化
- キャッシュ戦略の実装

### バックエンド
- Django ORM クエリの最適化（select_related, prefetch_related）
- Redis を使用したキャッシング（django-redis）
- データベース接続プールの設定

### 監視・ログ
- Django ログ設定による構造化ログ
- 無料枠での監視（Railway/Render標準機能）
- Sentry（無料枠）によるエラー追跡

## Scheduler Service（バックグラウンドタスク）

### 概要
Celery を使用したバックグラウンドタスク処理システム。予約リマインダー、通知送信、データクリーンアップなどの定期実行タスクを管理。

### 主要機能

#### 1. 予約リマインダー
```python
@shared_task
def send_booking_reminder():
    """24時間後の予約にリマインダーを送信"""
    tomorrow = timezone.now() + timedelta(hours=24)
    bookings = Booking.objects.filter(
        start_time__date=tomorrow.date(),
        status='confirmed',
        user__line_user_id__isnull=False
    )
    
    for booking in bookings:
        send_line_message(
            booking.user.line_user_id,
            f"明日 {booking.start_time.strftime('%H:%M')} からの予約のリマインダーです。"
        )

@shared_task
def send_booking_final_reminder():
    """1時間後の予約に最終確認を送信"""
    one_hour_later = timezone.now() + timedelta(hours=1)
    bookings = Booking.objects.filter(
        start_time__lte=one_hour_later,
        start_time__gte=timezone.now() + timedelta(minutes=50),
        status='confirmed',
        user__line_user_id__isnull=False
    )
    
    for booking in bookings:
        send_line_message(
            booking.user.line_user_id,
            f"1時間後に予約があります。お気をつけてお越しください。"
        )
```

#### 2. 定期実行スケジュール
```python
# celery_beat_schedule in settings.py
CELERY_BEAT_SCHEDULE = {
    'send-daily-reminders': {
        'task': 'bookings.tasks.send_booking_reminder',
        'schedule': crontab(hour=9, minute=0),  # 毎日9:00に実行
    },
    'send-hourly-final-reminders': {
        'task': 'bookings.tasks.send_booking_final_reminder',
        'schedule': crontab(minute=0),  # 毎時0分に実行
    },
    'cleanup-old-bookings': {
        'task': 'bookings.tasks.cleanup_old_bookings',
        'schedule': crontab(hour=2, minute=0),  # 毎日2:00に実行
    },
}
```

#### 3. データクリーンアップ
```python
@shared_task
def cleanup_old_bookings():
    """完了から30日経過した予約データをアーカイブ"""
    cutoff_date = timezone.now() - timedelta(days=30)
    old_bookings = Booking.objects.filter(
        status='completed',
        updated_at__lt=cutoff_date
    )
    
    # アーカイブテーブルに移動またはステータス更新
    old_bookings.update(status='archived')
```

#### 4. LINE通知タスク
```python
@shared_task
def send_line_notification(user_id, message, quick_reply=None):
    """LINE通知の非同期送信"""
    try:
        line_bot_api.push_message(
            user_id,
            TextSendMessage(text=message, quick_reply=quick_reply)
        )
    except LineBotApiError as e:
        # エラーログ記録
        logger.error(f"LINE notification failed: {e}")
```

### 無料クラウドサービス構成
- **フロントエンド**: Vercel（無料枠で十分な帯域とビルド時間）
- **バックエンド**: Railway（月500時間無料）またはRender（月750時間無料）
- **データベース**: Railway PostgreSQL（月5GB無料）またはSupabase（月500MB無料）
- **Redis**: Railway Redis（月25MB無料）またはUpstash（月10,000リクエスト無料）
- **Celery**: バックエンドと同一コンテナで実行（無料枠内で運用）