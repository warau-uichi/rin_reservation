#!/usr/bin/env python
"""Demo data setup script for LINE authentication testing
デモ用データセットアップスクリプト
"""

import os
import sys
from datetime import datetime, time, timedelta
from decimal import Decimal

import django

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "acupuncture_booking.settings")
sys.path.append("/app")
django.setup()

from bookings.models import Booking
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from services.models import Service
from staff.models import (
    Staff,
    StaffGroup,
    StaffService,
    WorkingHours,
)
from salons.models import Salon, TimeSlotSettings

User = get_user_model()


def ensure_staff_groups():
    """Ensure staff-related auth groups exist."""
    for group in StaffGroup:
        Group.objects.get_or_create(name=group.value)


def ensure_staff_user(staff_info):
    """Create or update a Django user for staff demo account."""
    username = staff_info["email"].split("@")[0]
    user_defaults = {
        "display_name": staff_info["name"],
        "email": staff_info["email"],
        "registration_source": "staff",
        "line_user_id": f"staff_demo_{username}",
    }
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            **user_defaults,
            "password": "pbkdf2_sha256$260000$demo$QNEPeWr41chBNUvoQBvKz3GyvakhS9veB/u6sQBe7F0=",  # 'password123'
        },
    )
    if not created:
        for key, value in user_defaults.items():
            setattr(user, key, value)
        user.save(update_fields=list(user_defaults.keys()))
    return user


def create_demo_data():
    """Create comprehensive demo data for testing"""
    print("🔧 Creating demo data for LINE authentication testing...")

    ensure_staff_groups()

    salon, _ = Salon.objects.get_or_create(name='デモサロン')

    # 1. Create TimeSlotSettings
    time_settings, created = TimeSlotSettings.objects.get_or_create(
        salon=salon,
        is_active=True,
        defaults={
            "slot_duration_minutes": 30,
            "business_start_time": time(9, 0),
            "business_end_time": time(18, 0),
            "effective_from": datetime.today().date(),
        },
    )
    print(f"⏰ Time settings: {'Created' if created else 'Already exists'}")

    # 2. Create Services with realistic data
    services_data = [
        {
            "name": "鍼灸治療（標準コース）",
            "description": "肩こり・腰痛・神経痛の改善に効果的な鍼灸治療です。初回の方にもおすすめです。",
            "duration": 60,
            "price": Decimal("6000.00"),
            "is_active": True,
        },
        {
            "name": "美容鍼",
            "description": "お顔の血行促進とリフトアップ効果が期待できる美容鍼治療です。",
            "duration": 90,
            "price": Decimal("8000.00"),
            "is_active": True,
        },
        {
            "name": "リラクゼーションマッサージ",
            "description": "全身の疲れを癒すリラクゼーションマッサージです。",
            "duration": 45,
            "price": Decimal("4500.00"),
            "is_active": True,
        },
        {
            "name": "カッピング療法",
            "description": "吸い玉を使った血行促進療法です。デトックス効果も期待できます。",
            "duration": 30,
            "price": Decimal("3500.00"),
            "is_active": True,
        },
        {
            "name": "鍼灸＋マッサージコンビネーション",
            "description": "鍼灸治療とマッサージを組み合わせた贅沢なコースです。",
            "duration": 120,
            "price": Decimal("12000.00"),
            "is_active": True,
        },
    ]

    services = []
    for service_data in services_data:
        service, created = Service.objects.get_or_create(
            name=service_data["name"],
            defaults=service_data,
        )
        services.append(service)
        print(f"💆 Service '{service.name}': {'Created' if created else 'Updated'}")

    # 3. Create Staff with detailed profiles
    staff_data = [
        {
            "name": "田中 美咲",
            "email": "tanaka@acupuncture-clinic.com",
            "role": "staff",
            "is_active": True,
        },
        {
            "name": "佐藤 健太郎",
            "email": "sato@acupuncture-clinic.com",
            "role": "admin",
            "is_active": True,
        },
        {
            "name": "山田 花子",
            "email": "yamada@acupuncture-clinic.com",
            "role": "staff",
            "is_active": True,
        },
    ]

    staff_members = []
    for staff_info in staff_data:
        staff_user = ensure_staff_user(staff_info)
        staff, created = Staff.objects.get_or_create(
            email=staff_info["email"],
            defaults={
                **staff_info,
                "user": staff_user,
                "salon": salon,
            },
        )
        if not created and staff.user != staff_user:
            staff.user = staff_user
            staff.role = staff_info["role"]
            staff.save(update_fields=["user", "role"])
        if staff.salon_id != salon.id:
            staff.salon = salon
            staff.save(update_fields=["salon"])
        staff_members.append(staff)
        print(f"👨‍⚕️ Staff '{staff.name}': {'Created' if created else 'Updated'}")

    # 4. Create StaffService relationships with skill levels
    staff_service_mappings = [
        # 田中美咲 - マッサージとカッピング専門
        (staff_members[0], [services[2], services[3]], [5, 4]),
        # 佐藤健太郎 - 院長、全サービス対応
        (staff_members[1], services, [5, 5, 4, 4, 5]),
        # 山田花子 - 鍼灸治療と美容鍼専門
        (staff_members[2], [services[0], services[1]], [4, 5]),
    ]

    for staff, staff_services, skill_levels in staff_service_mappings:
        for service, skill_level in zip(staff_services, skill_levels):
            staff_service, created = StaffService.objects.get_or_create(
                staff=staff,
                service=service,
                defaults={"skill_level": skill_level},
            )
            if created:
                print(
                    f"🔗 StaffService: {staff.name} - {service.name} (Skill: {skill_level})"
                )

    # 5. Create Working Hours (Monday to Saturday)
    working_schedule = {
        # 平日 (月-金)
        "weekdays": {
            "days": [1, 2, 3, 4, 5],  # Monday to Friday
            "start": time(9, 0),
            "end": time(18, 0),
            "lunch_start": time(12, 0),
            "lunch_end": time(13, 0),
        },
        # 土曜日
        "saturday": {
            "days": [6],  # Saturday
            "start": time(9, 0),
            "end": time(16, 0),
            "lunch_start": time(12, 0),
            "lunch_end": time(13, 0),
        },
    }

    for staff in staff_members:
        # 平日の勤務時間
        for day in working_schedule["weekdays"]["days"]:
            # 勤務時間
            working_hour, created = WorkingHours.objects.get_or_create(
                staff=staff,
                day_of_week=day,
                schedule_type="work",
                defaults={
                    "start_time": working_schedule["weekdays"]["start"],
                    "end_time": working_schedule["weekdays"]["end"],
                },
            )

            # 昼休み
            lunch_break, created = WorkingHours.objects.get_or_create(
                staff=staff,
                day_of_week=day,
                schedule_type="break",
                defaults={
                    "start_time": working_schedule["weekdays"]["lunch_start"],
                    "end_time": working_schedule["weekdays"]["lunch_end"],
                },
            )

        # 土曜日の勤務時間
        for day in working_schedule["saturday"]["days"]:
            working_hour, created = WorkingHours.objects.get_or_create(
                staff=staff,
                day_of_week=day,
                schedule_type="work",
                defaults={
                    "start_time": working_schedule["saturday"]["start"],
                    "end_time": working_schedule["saturday"]["end"],
                },
            )

            lunch_break, created = WorkingHours.objects.get_or_create(
                staff=staff,
                day_of_week=day,
                schedule_type="break",
                defaults={
                    "start_time": working_schedule["saturday"]["lunch_start"],
                    "end_time": working_schedule["saturday"]["lunch_end"],
                },
            )

    print("📅 Working hours created for all staff members")

    # 6. Create sample demo users (for testing without LINE)
    demo_users_data = [
        {
            "line_user_id": "demo_user_001",
            "display_name": "デモユーザー 太郎",
            "registration_source": "line",
            "phone": "090-1234-5678",
        },
        {
            "line_user_id": "demo_user_002",
            "display_name": "テストユーザー 花子",
            "registration_source": "line",
            "phone": "090-8765-4321",
        },
    ]

    demo_users = []
    for user_data in demo_users_data:
        user, created = User.objects.get_or_create(
            line_user_id=user_data["line_user_id"],
            defaults=user_data,
        )
        demo_users.append(user)
        print(
            f"👤 Demo user '{user.display_name}': {'Created' if created else 'Already exists'}"
        )

    # 7. Create some sample bookings for demonstration
    import pytz

    tz = pytz.timezone("Asia/Tokyo")
    today = datetime.today()

    # 来週の予約をいくつか作成
    next_week = today + timedelta(days=7)
    sample_bookings = [
        {
            "user": demo_users[0],
            "service": services[0],  # 鍼灸治療
            "staff": staff_members[1],  # 佐藤院長
            "start_time": next_week.replace(hour=10, minute=0, second=0, microsecond=0),
            "end_time": next_week.replace(hour=11, minute=0, second=0, microsecond=0),
            "service_name_at_booking": services[0].name,
            "service_price_at_booking": services[0].price,
            "service_duration_at_booking": services[0].duration,
            "notes": "デモ予約：肩こりの治療をお願いします",
        },
        {
            "user": demo_users[1],
            "service": services[1],  # 美容鍼
            "staff": staff_members[2],  # 山田さん
            "start_time": next_week.replace(hour=14, minute=0, second=0, microsecond=0)
            + timedelta(days=1),
            "end_time": next_week.replace(hour=15, minute=30, second=0, microsecond=0)
            + timedelta(days=1),
            "service_name_at_booking": services[1].name,
            "service_price_at_booking": services[1].price,
            "service_duration_at_booking": services[1].duration,
            "notes": "デモ予約：美容鍼の初回体験です",
        },
        {
            "user": demo_users[0],
            "service": services[2],  # マッサージ
            "staff": staff_members[0],  # 田中さん
            "start_time": next_week.replace(hour=15, minute=30, second=0, microsecond=0)
            + timedelta(days=2),
            "end_time": next_week.replace(hour=16, minute=15, second=0, microsecond=0)
            + timedelta(days=2),
            "service_name_at_booking": services[2].name,
            "service_price_at_booking": services[2].price,
            "service_duration_at_booking": services[2].duration,
            "notes": "デモ予約：全身マッサージでリラックスしたいです",
        },
    ]

    for booking_data in sample_bookings:
        booking_start_datetime = tz.localize(
            booking_data["start_time"],
        )
        booking_end_datetime = tz.localize(
            booking_data["end_time"],
        )

        booking, created = Booking.objects.get_or_create(
            user=booking_data["user"],
            service=booking_data["service"],
            staff=booking_data["staff"],
            start_time=booking_start_datetime,
            end_time=booking_end_datetime,
            service_name_at_booking=booking_data["service_name_at_booking"],
            service_price_at_booking=booking_data["service_price_at_booking"],
            service_duration_at_booking=booking_data["service_duration_at_booking"],
            defaults={
                "booking_source": "line",
                "notes": booking_data["notes"],
            },
        )

        if created:
            print(
                f"📅 Sample booking: {booking.user.display_name} - {booking.service.name} on {booking.start_time.strftime('%Y-%m-%d %H:%M')} - {booking.end_time.strftime('%Y-%m-%d %H:%M')}"
            )

    print("\n✅ Demo data creation completed!")
    print("\n📊 Summary:")
    print(f"   - Services: {Service.objects.count()}")
    print(f"   - Staff: {Staff.objects.count()}")
    print(f"   - Users: {User.objects.count()}")
    print(f"   - Bookings: {Booking.objects.count()}")
    print(f"   - Staff-Service relationships: {StaffService.objects.count()}")
    print(f"   - Working hours entries: {WorkingHours.objects.count()}")

    print("\n🌐 You can now test the system:")
    print("   - Frontend: http://localhost:3000")
    print("   - Backend API: http://localhost:8000/api/v1/")
    print("   - Admin panel: http://localhost:8000/admin/")
    print("   - API docs: http://localhost:8000/api/docs/")


def main():
    """Main function"""
    try:
        create_demo_data()
    except Exception as e:
        print(f"❌ Error creating demo data: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
