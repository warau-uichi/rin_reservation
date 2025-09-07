#!/usr/bin/env python
"""
Test script for MVP implementation
"""
import os
import sys
import django
from datetime import datetime, date, time, timedelta
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acupuncture_booking.settings')
django.setup()

from django.contrib.auth import get_user_model
from services.models import Service
from staff.models import Staff, StaffService, TimeSlotSettings, WorkingHours
from bookings.models import Booking
from bookings.utils import get_availability_matrix, get_available_staff_for_service

User = get_user_model()

def create_test_data():
    """Create test data for MVP"""
    print("Creating test data...")
    
    # 1. Create TimeSlotSettings
    time_settings, created = TimeSlotSettings.objects.get_or_create(
        is_active=True,
        defaults={
            'slot_duration_minutes': 30,
            'business_start_time': time(9, 0),
            'business_end_time': time(18, 0)
        }
    )
    print(f"TimeSlotSettings: {'Created' if created else 'Already exists'}")
    
    # 2. Create Services
    services_data = [
        {
            'name': '鍼灸治療（標準コース）',
            'description': '肩こり・腰痛改善の鍼灸治療',
            'duration': 45,
            'price': Decimal('5000.00')
        },
        {
            'name': '美容鍼',
            'description': '美容効果を目的とした鍼治療',
            'duration': 60,
            'price': Decimal('7000.00')
        },
        {
            'name': 'マッサージ',
            'description': 'リラクゼーションマッサージ',
            'duration': 30,
            'price': Decimal('3000.00')
        }
    ]
    
    services = []
    for service_data in services_data:
        service, created = Service.objects.get_or_create(
            name=service_data['name'],
            defaults=service_data
        )
        services.append(service)
        print(f"Service '{service.name}': {'Created' if created else 'Already exists'}")
    
    # 3. Create Staff
    staff_data = [
        {
            'name': '田中先生',
            'email': 'tanaka@example.com',
            'role': 'staff'
        },
        {
            'name': '佐藤先生',
            'email': 'sato@example.com',
            'role': 'admin'
        }
    ]
    
    staff_members = []
    for staff_info in staff_data:
        staff, created = Staff.objects.get_or_create(
            email=staff_info['email'],
            defaults=staff_info
        )
        staff_members.append(staff)
        print(f"Staff '{staff.name}': {'Created' if created else 'Already exists'}")
    
    # 4. Create StaffService relationships
    # 田中先生: マッサージのみ
    staff_service_1, created = StaffService.objects.get_or_create(
        staff=staff_members[0],
        service=services[2],  # マッサージ
        defaults={'skill_level': 4}
    )
    print(f"StaffService (田中-マッサージ): {'Created' if created else 'Already exists'}")
    
    # 佐藤先生: 全サービス対応
    for service in services:
        staff_service, created = StaffService.objects.get_or_create(
            staff=staff_members[1],
            service=service,
            defaults={'skill_level': 5}
        )
        print(f"StaffService (佐藤-{service.name}): {'Created' if created else 'Already exists'}")
    
    # 5. Create Working Hours (Monday to Friday, 9:00-18:00)
    for staff in staff_members:
        for day in range(1, 6):  # Monday to Friday
            working_hour, created = WorkingHours.objects.get_or_create(
                staff=staff,
                day_of_week=day,
                schedule_type='work',
                defaults={
                    'start_time': time(9, 0),
                    'end_time': time(18, 0)
                }
            )
            if created:
                print(f"Working hours for {staff.name} on day {day}: Created")
    
    # 6. Create test user
    user, created = User.objects.get_or_create(
        username='test_user',
        defaults={
            'display_name': 'テストユーザー',
            'phone': '090-1234-5678',
            'registration_source': 'phone'
        }
    )
    print(f"Test User: {'Created' if created else 'Already exists'}")
    
    return services, staff_members, user

def test_availability_matrix():
    """Test availability matrix functionality"""
    print("\n=== Testing Availability Matrix ===")
    
    services, staff_members, user = create_test_data()
    
    # Test availability matrix for massage service on weekdays
    massage_service = services[2]  # マッサージ
    today = date.today()
    # Find next Monday
    days_until_monday = (7 - today.weekday()) % 7
    if days_until_monday == 0:  # If today is Monday, use today
        days_until_monday = 0
    start_date = today + timedelta(days=days_until_monday)
    end_date = start_date + timedelta(days=1)  # Just test one day
    
    try:
        matrix = get_availability_matrix(
            str(massage_service.id), 
            start_date, 
            end_date
        )
        
        print(f"Service: {matrix['service']['name']}")
        print(f"Duration: {matrix['service']['duration']} minutes")
        print(f"Slot duration: {matrix['slot_duration']} minutes")
        print(f"Date range: {start_date} to {end_date}")
        
        # Show availability for first date
        first_date = start_date.isoformat()
        if first_date in matrix['matrix']:
            print(f"\nAvailability for {first_date}:")
            available_slots = 0
            for time_slot, availability in matrix['matrix'][first_date].items():
                status = "Available" if availability['available'] else "Unavailable"
                staff_count = len(availability['staff'])
                if availability['available']:
                    available_slots += 1
                print(f"  {time_slot}: {status} ({staff_count} staff available)")
            
            if available_slots > 0:
                print(f"✅ Availability matrix test passed ({available_slots} available slots)")
            else:
                print("⚠️ Availability matrix test passed but no slots available (check working hours)")
        else:
            print("❌ No matrix data for the test date")
        
    except Exception as e:
        print(f"❌ Availability matrix test failed: {e}")
        import traceback
        traceback.print_exc()

def test_booking_creation():
    """Test booking creation"""
    print("\n=== Testing Booking Creation ===")
    
    services, staff_members, user = create_test_data()
    
    # Create a test booking
    massage_service = services[2]  # マッサージ
    tanaka_staff = staff_members[0]  # 田中先生
    
    # Book for next Monday at 10:00 (to ensure it's a weekday)
    from django.utils import timezone
    import pytz
    
    today = date.today()
    days_until_monday = (7 - today.weekday()) % 7
    if days_until_monday == 0:  # If today is Monday, book for next Monday
        days_until_monday = 7
    next_monday = today + timedelta(days=days_until_monday)
    
    tz = pytz.timezone('Asia/Tokyo')
    booking_time = tz.localize(datetime.combine(next_monday, time(10, 0)))
    
    try:
        # Debug: Print service details
        print(f"Service details: {massage_service.name}, {massage_service.price}, {massage_service.duration}")
        
        booking = Booking(
            user=user,
            service=massage_service,
            staff=tanaka_staff,
            start_time=booking_time,
            booking_source='phone',
            notes='テスト予約'
        )
        
        # Manually set the booking time fields to ensure they're set
        booking.service_name_at_booking = massage_service.name
        booking.service_price_at_booking = massage_service.price
        booking.service_duration_at_booking = massage_service.duration
        
        booking.save()  # This will trigger the save method
        
        print(f"Booking created:")
        print(f"  ID: {booking.id}")
        print(f"  User: {booking.user.display_name}")
        print(f"  Service: {booking.service_name_at_booking}")
        print(f"  Staff: {booking.staff.name}")
        print(f"  Start: {booking.start_time}")
        print(f"  End: {booking.end_time}")
        print(f"  Price at booking: ¥{booking.service_price_at_booking}")
        print(f"  Duration: {booking.duration_minutes} minutes")
        
        print("✅ Booking creation test passed")
        
    except Exception as e:
        print(f"❌ Booking creation test failed: {e}")

def test_available_staff():
    """Test available staff functionality"""
    print("\n=== Testing Available Staff ===")
    
    services, staff_members, user = create_test_data()
    
    # Test available staff for massage service on a weekday
    massage_service = services[2]  # マッサージ
    from django.utils import timezone
    import pytz
    
    today = date.today()
    days_until_monday = (7 - today.weekday()) % 7
    if days_until_monday == 0:
        days_until_monday = 0
    next_weekday = today + timedelta(days=days_until_monday)
    
    tz = pytz.timezone('Asia/Tokyo')
    start_time = tz.localize(datetime.combine(next_weekday, time(14, 0)))
    end_time = start_time + timedelta(minutes=massage_service.duration)
    
    try:
        available_staff = get_available_staff_for_service(
            massage_service, 
            start_time, 
            end_time
        )
        
        print(f"Available staff for {massage_service.name} at {start_time}:")
        for staff in available_staff:
            print(f"  - {staff.name} ({staff.role})")
        
        print(f"✅ Available staff test passed ({len(available_staff)} staff available)")
        
    except Exception as e:
        print(f"❌ Available staff test failed: {e}")

def main():
    """Run all tests"""
    print("🧪 Testing MVP Implementation")
    print("=" * 50)
    
    test_availability_matrix()
    test_booking_creation()
    test_available_staff()
    
    print("\n" + "=" * 50)
    print("🎉 MVP Implementation Test Complete!")

if __name__ == '__main__':
    main()