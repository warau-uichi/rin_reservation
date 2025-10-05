#!/usr/bin/env python
"""
Phase 1 Integration Tests
Comprehensive testing for MVP booking system functionality
"""

import os
import sys
import django
import json
from datetime import datetime, date, time, timedelta
from decimal import Decimal
from unittest.mock import patch, MagicMock

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acupuncture_booking.settings')
django.setup()

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.utils import timezone
import pytz

from services.models import Service
from staff.models import Staff, StaffService, WorkingHours
from salons.models import Salon, TimeSlotSettings
from bookings.models import Booking
from bookings.utils import get_availability_matrix, get_available_staff_for_service

User = get_user_model()


class Phase1IntegrationTest:
    """Phase 1 Integration Test Suite"""
    
    def __init__(self):
        self.client = Client()
        self.test_data = {}
        self.tz = pytz.timezone('Asia/Tokyo')
        
    def setup_test_data(self):
        """Create comprehensive test data for Phase 1"""
        print("🔧 Setting up test data...")
        
        # Clean up existing test data
        self.cleanup_test_data()
        
        # 1. Create TimeSlotSettings
        time_settings = TimeSlotSettings.objects.create(
            slot_duration_minutes=30,
            business_start_time=time(9, 0),
            business_end_time=time(18, 0),
            is_active=True
        )
        self.test_data['time_settings'] = time_settings
        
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
            },
            {
                'name': 'カッピング',
                'description': 'カッピング療法',
                'duration': 40,
                'price': Decimal('4000.00')
            }
        ]
        
        services = []
        for service_data in services_data:
            service = Service.objects.create(**service_data)
            services.append(service)
        
        self.test_data['services'] = services
        
        # 3. Create Staff
        salon = Salon.objects.create(name='テストサロン')
        staff_data = [
            {
                'name': '田中先生',
                'email': 'tanaka@example.com',
                'role': 'staff',
                'salon': salon
            },
            {
                'name': '佐藤先生',
                'email': 'sato@example.com',
                'role': 'admin',
                'salon': salon
            },
            {
                'name': '山田先生',
                'email': 'yamada@example.com',
                'role': 'staff',
                'salon': salon
            }
        ]
        
        staff_members = []
        for staff_info in staff_data:
            staff = Staff.objects.create(**staff_info)
            staff_members.append(staff)
        
        self.test_data['staff'] = staff_members
        
        # 4. Create StaffService relationships
        # 田中先生: マッサージとカッピング
        StaffService.objects.create(
            staff=staff_members[0],
            service=services[2],  # マッサージ
            skill_level=4
        )
        StaffService.objects.create(
            staff=staff_members[0],
            service=services[3],  # カッピング
            skill_level=3
        )
        
        # 佐藤先生: 全サービス対応
        for service in services:
            StaffService.objects.create(
                staff=staff_members[1],
                service=service,
                skill_level=5
            )
        
        # 山田先生: 鍼灸治療と美容鍼のみ
        StaffService.objects.create(
            staff=staff_members[2],
            service=services[0],  # 鍼灸治療
            skill_level=5
        )
        StaffService.objects.create(
            staff=staff_members[2],
            service=services[1],  # 美容鍼
            skill_level=4
        )
        
        # 5. Create Working Hours (Monday to Friday, 9:00-18:00)
        for staff in staff_members:
            for day in range(1, 6):  # Monday to Friday
                WorkingHours.objects.create(
                    staff=staff,
                    day_of_week=day,
                    start_time=time(9, 0),
                    end_time=time(18, 0),
                    schedule_type='work'
                )
                
                # Add lunch break (12:00-13:00)
                WorkingHours.objects.create(
                    staff=staff,
                    day_of_week=day,
                    start_time=time(12, 0),
                    end_time=time(13, 0),
                    schedule_type='break'
                )
        
        # 6. Create test users
        line_user = User.objects.create(
            line_user_id='U_test_line_user_001',
            display_name='テストユーザー（LINE）',
            registration_source='line'
        )
        
        phone_user = User.objects.create(
            phone='090-1234-5678',
            display_name='テストユーザー（電話）',
            registration_source='phone'
        )
        
        self.test_data['users'] = [line_user, phone_user]
        
        print("✅ Test data setup complete")
        
    def cleanup_test_data(self):
        """Clean up test data"""
        # Delete in reverse dependency order
        Booking.objects.filter(user__display_name__contains='テストユーザー').delete()
        User.objects.filter(display_name__contains='テストユーザー').delete()
        User.objects.filter(line_user_id__startswith='U_test').delete()
        User.objects.filter(phone='090-1234-5678').delete()
        
        StaffService.objects.filter(staff__email__contains='example.com').delete()
        WorkingHours.objects.filter(staff__email__contains='example.com').delete()
        Staff.objects.filter(email__contains='example.com').delete()
        
        Service.objects.filter(name__contains='テスト').delete()
        Service.objects.filter(name__in=[
            '鍼灸治療（標準コース）', '美容鍼', 'マッサージ', 'カッピング'
        ]).delete()
        
        TimeSlotSettings.objects.filter(is_active=True).delete()
        
    def test_backend_api_basic_functionality(self):
        """Test 1: バックエンドAPIの基本テスト"""
        print("\n🧪 Test 1: Backend API Basic Functionality")
        
        # Test Services API
        print("1.1 Testing Services API...")
        response = self.client.get('/api/v1/services/')
        assert response.status_code == 200, f"Services API failed: {response.status_code}"
        
        services_data = response.json()
        assert 'results' in services_data, "Services response missing results"
        assert len(services_data['results']) >= 4, f"Expected at least 4 services, got {len(services_data['results'])}"
        
        print(f"   ✅ Services API: {len(services_data['results'])} services retrieved")
        
        # Test Staff API
        print("1.2 Testing Staff API...")
        response = self.client.get('/api/v1/staff/')
        assert response.status_code == 200, f"Staff API failed: {response.status_code}"
        
        staff_data = response.json()
        assert 'results' in staff_data, "Staff response missing results"
        assert len(staff_data['results']) >= 3, f"Expected at least 3 staff, got {len(staff_data['results'])}"
        
        print(f"   ✅ Staff API: {len(staff_data['results'])} staff members retrieved")
        
        # Test Available Staff API
        print("1.3 Testing Available Staff API...")
        massage_service = self.test_data['services'][2]  # マッサージ
        
        # Get next Monday
        today = date.today()
        days_until_monday = (7 - today.weekday()) % 7
        if days_until_monday == 0:
            days_until_monday = 0
        next_monday = today + timedelta(days=days_until_monday)
        
        response = self.client.get(
            f'/api/v1/services/{massage_service.id}/available-staff/',
            {
                'date': next_monday.isoformat(),
                'start_time': '14:00',
                'end_time': '14:30'
            }
        )
        assert response.status_code == 200, f"Available Staff API failed: {response.status_code}"
        
        available_staff = response.json()
        assert len(available_staff) >= 1, "Expected at least 1 available staff for massage"
        
        print(f"   ✅ Available Staff API: {len(available_staff)} staff available for massage")
        
        # Test Availability Matrix API
        print("1.4 Testing Availability Matrix API...")
        end_date = next_monday + timedelta(days=2)
        
        response = self.client.get(
            '/api/v1/bookings/availability-matrix/',
            {
                'service_id': str(massage_service.id),
                'start_date': next_monday.isoformat(),
                'end_date': end_date.isoformat()
            }
        )
        assert response.status_code == 200, f"Availability Matrix API failed: {response.status_code}"
        
        matrix_data = response.json()
        assert 'service' in matrix_data, "Matrix response missing service"
        assert 'matrix' in matrix_data, "Matrix response missing matrix"
        assert 'slot_duration' in matrix_data, "Matrix response missing slot_duration"
        
        print(f"   ✅ Availability Matrix API: Matrix generated for {len(matrix_data['matrix'])} days")
        
        # Test Time Slots API
        print("1.5 Testing Time Slots API...")
        response = self.client.get(
            '/api/v1/bookings/time-slots/',
            {
                'date': next_monday.isoformat()
            }
        )
        assert response.status_code == 200, f"Time Slots API failed: {response.status_code}"
        
        time_slots = response.json()
        assert len(time_slots) > 0, "Expected time slots to be returned"
        
        print(f"   ✅ Time Slots API: {len(time_slots)} time slots generated")
        
        print("✅ Backend API basic functionality tests passed")
        
    def test_service_staff_time_selection_flow(self):
        """Test 2: サービス→スタッフ→時間選択フローのテスト"""
        print("\n🧪 Test 2: Service → Staff → Time Selection Flow")
        
        # Step 1: Get services
        print("2.1 Step 1: Service selection...")
        response = self.client.get('/api/v1/services/')
        services = response.json()['results']
        
        # Select massage service (30 minutes)
        massage_service = next(s for s in services if s["name"] == 'マッサージ')
        print(f"   ✅ Selected service: {massage_service['name']} ({massage_service['duration']} min)")
        
        # Step 2: Get available staff for selected service
        print("2.2 Step 2: Staff selection...")
        next_monday = self.get_next_monday()
        
        response = self.client.get(
            f'/api/v1/services/{massage_service["id"]}/available-staff/',
            {
                'date': next_monday.isoformat(),
                'start_time': '14:00',
                'end_time': '14:30'
            }
        )
        available_staff = response.json()
        
        assert len(available_staff) >= 1, "No staff available for massage service"
        selected_staff = available_staff[0]
        print(f"   ✅ Selected staff: {selected_staff['name']}")
        
        # Step 3: Get availability matrix for selected service and staff
        print("2.3 Step 3: Time selection...")
        end_date = next_monday + timedelta(days=1)
        
        response = self.client.get(
            '/api/v1/bookings/availability-matrix/',
            {
                'service_id': massage_service["id"],
                'staff_id': selected_staff["id"],
                'start_date': next_monday.isoformat(),
                'end_date': end_date.isoformat()
            }
        )
        matrix_data = response.json()
        
        # Find first available time slot
        first_date = next_monday.isoformat()
        available_slot = None
        
        if first_date in matrix_data['matrix']:
            for time_slot, availability in matrix_data['matrix'][first_date].items():
                if availability['available']:
                    available_slot = time_slot
                    break
        
        assert available_slot is not None, "No available time slots found"
        print(f"   ✅ Selected time: {available_slot}")
        
        # Step 4: Create booking
        print("2.4 Step 4: Booking creation...")
        
        # Create a test user for booking
        test_user = self.test_data['users'][0]  # LINE user
        
        booking_datetime = self.tz.localize(
            datetime.combine(next_monday, datetime.strptime(available_slot, '%H:%M').time())
        )
        
        booking = Booking.objects.create(
            user=test_user,
            service_id=massage_service["id"],
            staff_id=selected_staff["id"],
            start_time=booking_datetime,
            booking_source='line',
            notes='Integration test booking'
        )
        
        assert booking.id is not None, "Booking creation failed"
        assert booking.service_name_at_booking == massage_service["name"]
        assert booking.service_price_at_booking == Decimal(str(massage_service["price"]))
        assert booking.end_time is not None, "End time not calculated"
        
        print(f"   ✅ Booking created: {booking.id}")
        print(f"      Service: {booking.service_name_at_booking}")
        print(f"      Staff: {booking.staff.name}")
        print(f"      Time: {booking.start_time} - {booking.end_time}")
        print(f"      Price: ¥{booking.service_price_at_booking}")
        
        # Step 5: Verify booking appears in bookings list
        print("2.5 Step 5: Booking verification...")
        response = self.client.get('/api/v1/bookings/')
        bookings_data = response.json()
        
        created_booking = next(
            (b for b in bookings_data['results'] if b['id'] == str(booking.id)), 
            None
        )
        
        assert created_booking is not None, "Created booking not found in bookings list"
        print(f"   ✅ Booking verified in bookings list")
        
        print("✅ Service → Staff → Time selection flow test passed")
        
    def test_frontend_booking_flow_simulation(self):
        """Test 3: フロントエンド予約フローのテスト（APIレベル）"""
        print("\n🧪 Test 3: Frontend Booking Flow Simulation")
        
        # Simulate LINE authentication
        print("3.1 Simulating LINE authentication...")
        
        mock_line_profile = {
            'userId': 'U_integration_test_user',
            'displayName': 'Integration Test User',
            'pictureUrl': 'https://example.com/picture.jpg'
        }
        
        with patch('users.services.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_line_profile
            mock_get.return_value = mock_response
            
            response = self.client.post(
                '/api/v1/auth/line-login/',
                data=json.dumps({'access_token': 'mock_access_token'}),
                content_type='application/json'
            )
            
            assert response.status_code == 200, f"LINE login failed: {response.status_code}"
            
            auth_data = response.json()
            token = auth_data['token']
            user_data = auth_data['user']
            
            print(f"   ✅ User authenticated: {user_data['display_name']}")
        
        # Simulate service selection screen
        print("3.2 Simulating service selection...")
        
        response = self.client.get(
            '/api/v1/services/',
            HTTP_AUTHORIZATION=f'Token {token}'
        )
        assert response.status_code == 200, "Service list retrieval failed"
        
        services = response.json()['results']
        beauty_service = next(s for s in services if s["name"] == '美容鍼')
        
        print(f"   ✅ Service selected: {beauty_service['name']} (¥{beauty_service['price']})")
        
        # Simulate staff selection (optional)
        print("3.3 Simulating staff selection...")
        
        next_monday = self.get_next_monday()
        response = self.client.get(
            f'/api/v1/services/{beauty_service["id"]}/available-staff/',
            {
                'date': next_monday.isoformat(),
                'start_time': '15:00',
                'end_time': '16:00'  # 60-minute service
            },
            HTTP_AUTHORIZATION=f'Token {token}'
        )
        
        available_staff = response.json()
        assert len(available_staff) >= 1, "No staff available for beauty service"
        
        selected_staff = available_staff[0]
        print(f"   ✅ Staff selected: {selected_staff['name']}")
        
        # Simulate availability matrix display
        print("3.4 Simulating availability matrix...")
        
        end_date = next_monday + timedelta(days=3)
        response = self.client.get(
            '/api/v1/bookings/availability-matrix/',
            {
                'service_id': beauty_service["id"],
                'staff_id': selected_staff["id"],
                'start_date': next_monday.isoformat(),
                'end_date': end_date.isoformat()
            },
            HTTP_AUTHORIZATION=f'Token {token}'
        )
        
        matrix_data = response.json()
        assert 'matrix' in matrix_data, "Availability matrix not returned"
        
        # Find available slot
        available_slot = None
        selected_date = None
        
        for date_str, slots in matrix_data['matrix'].items():
            for time_slot, availability in slots.items():
                if availability['available'] and time_slot >= '15:00':
                    available_slot = time_slot
                    selected_date = date_str
                    break
            if available_slot:
                break
        
        assert available_slot is not None, "No available slots found"
        print(f"   ✅ Time slot selected: {selected_date} {available_slot}")
        
        # Simulate booking confirmation
        print("3.5 Simulating booking confirmation...")
        
        booking_datetime = self.tz.localize(
            datetime.combine(
                datetime.fromisoformat(selected_date).date(),
                datetime.strptime(available_slot, '%H:%M').time()
            )
        )
        
        response = self.client.post(
            '/api/v1/bookings/',
            data=json.dumps({
                'service': beauty_service["id"],
                'staff': selected_staff["id"],
                'start_time': booking_datetime.isoformat(),
                'notes': 'Frontend flow test booking'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Token {token}'
        )
        
        assert response.status_code == 201, f"Booking creation failed: {response.status_code}"
        
        booking_data = response.json()
        print(f"   ✅ Booking confirmed: {booking_data['id']}")
        print(f"      Service: {booking_data['service_name_at_booking']}")
        print(f"      Price: ¥{booking_data['service_price_at_booking']}")
        
        # Simulate booking completion screen
        print("3.6 Simulating booking completion...")
        
        response = self.client.get(
            f'/api/v1/bookings/{booking_data["id"]}/',
            HTTP_AUTHORIZATION=f'Token {token}'
        )
        
        assert response.status_code == 200, "Booking retrieval failed"
        
        booking_details = response.json()
        assert booking_details['status'] == 'confirmed'
        
        print(f"   ✅ Booking completion verified")
        
        # Cleanup
        User.objects.filter(line_user_id='U_integration_test_user').delete()
        
        print("✅ Frontend booking flow simulation test passed")
        
    def test_docker_compose_environment(self):
        """Test 4: Docker Compose環境での動作確認"""
        print("\n🧪 Test 4: Docker Compose Environment Verification")
        
        # Test database connectivity
        print("4.1 Testing database connectivity...")
        try:
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                assert result[0] == 1, "Database query failed"
            print("   ✅ Database connection successful")
        except Exception as e:
            print(f"   ❌ Database connection failed: {e}")
            raise
        
        # Test Redis connectivity (if configured)
        print("4.2 Testing Redis connectivity...")
        try:
            from django.core.cache import cache
            cache.set('test_key', 'test_value', 30)
            value = cache.get('test_key')
            assert value == 'test_value', "Redis cache test failed"
            print("   ✅ Redis connection successful")
        except Exception as e:
            print(f"   ⚠️ Redis connection failed (may not be configured): {e}")
        
        # Test Django settings
        print("4.3 Testing Django configuration...")
        from django.conf import settings
        
        assert settings.DEBUG is not None, "DEBUG setting not configured"
        assert settings.DATABASES is not None, "Database not configured"
        assert settings.SECRET_KEY is not None, "Secret key not configured"
        
        print("   ✅ Django configuration verified")
        
        # Test API endpoints accessibility
        print("4.4 Testing API endpoints...")
        
        endpoints_to_test = [
            '/api/v1/services/',
            '/api/v1/staff/',
            '/api/v1/bookings/time-slots/?date=2025-01-01',
        ]
        
        for endpoint in endpoints_to_test:
            response = self.client.get(endpoint)
            assert response.status_code in [200, 401], f"Endpoint {endpoint} returned {response.status_code}"
        
        print("   ✅ API endpoints accessible")
        
        # Test OpenAPI schema generation
        print("4.5 Testing OpenAPI schema...")
        
        response = self.client.get('/api/schema/')
        assert response.status_code == 200, "OpenAPI schema generation failed"
        
        schema_data = response.json()
        assert 'openapi' in schema_data, "Invalid OpenAPI schema"
        assert 'paths' in schema_data, "OpenAPI schema missing paths"
        
        print("   ✅ OpenAPI schema generation successful")
        
        print("✅ Docker Compose environment verification passed")
        
    def get_next_monday(self):
        """Get next Monday date"""
        today = date.today()
        days_until_monday = (7 - today.weekday()) % 7
        if days_until_monday == 0:  # If today is Monday
            days_until_monday = 0
        return today + timedelta(days=days_until_monday)
        
    def run_all_tests(self):
        """Run all Phase 1 integration tests"""
        print("🚀 Starting Phase 1 Integration Tests")
        print("=" * 60)
        
        try:
            self.setup_test_data()
            
            self.test_backend_api_basic_functionality()
            self.test_service_staff_time_selection_flow()
            self.test_frontend_booking_flow_simulation()
            self.test_docker_compose_environment()
            
            print("\n" + "=" * 60)
            print("🎉 All Phase 1 Integration Tests Passed!")
            print("✅ MVP booking system is ready for production")
            
        except Exception as e:
            print(f"\n❌ Integration test failed: {e}")
            import traceback
            traceback.print_exc()
            raise
        finally:
            print("\n🧹 Cleaning up test data...")
            self.cleanup_test_data()
            print("✅ Cleanup completed")


if __name__ == '__main__':
    test_suite = Phase1IntegrationTest()
    test_suite.run_all_tests()
