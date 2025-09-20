from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status

from users.models import User
from services.models import Service
from bookings.models import Booking


class BookingManagementAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='password123',
            display_name='テストユーザー',
            line_user_id='line_123',
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            password='password123',
            display_name='別ユーザー',
            line_user_id='line_456',
        )

        self.service = Service.objects.create(
            name='美容鍼',
            description='美容効果のある鍼治療',
            duration=60,
            price=Decimal('8800.00'),
        )

        self.future_start = timezone.now() + timedelta(days=2)
        self.future_end = self.future_start + timedelta(minutes=self.service.duration)
        self.booking = Booking.objects.create(
            user=self.user,
            service=self.service,
            start_time=self.future_start,
            end_time=self.future_end,
            service_name_at_booking=self.service.name,
            service_price_at_booking=self.service.price,
            service_duration_at_booking=self.service.duration,
            notes='楽しみにしています',
        )

        # Another booking belonging to different user for list isolation
        Booking.objects.create(
            user=self.other_user,
            service=self.service,
            start_time=self.future_start + timedelta(days=1),
            end_time=self.future_end + timedelta(days=1),
            service_name_at_booking=self.service.name,
            service_price_at_booking=self.service.price,
            service_duration_at_booking=self.service.duration,
        )

        self.client.force_authenticate(user=self.user)

    def test_booking_list_returns_only_authenticated_user_bookings(self):
        url = reverse('bookings:booking-list-create')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = [item['id'] for item in response.data['results']]
        self.assertIn(str(self.booking.id), ids)
        self.assertEqual(len(ids), 1, "他ユーザーの予約が混在しています")

    def test_booking_detail_returns_booking_information(self):
        url = reverse('bookings:booking-detail', args=[self.booking.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], str(self.booking.id))
        self.assertEqual(response.data['service_name_at_booking'], self.service.name)
        self.assertEqual(response.data['status'], 'confirmed')

    def test_cancel_booking_within_window_marks_cancelled(self):
        url = reverse('bookings:booking-detail', args=[self.booking.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 'cancelled')

    def test_cancel_booking_outside_window_returns_error(self):
        late_start = timezone.now() + timedelta(hours=10)
        late_booking = Booking.objects.create(
            user=self.user,
            service=self.service,
            start_time=late_start,
            end_time=late_start + timedelta(minutes=self.service.duration),
            service_name_at_booking=self.service.name,
            service_price_at_booking=self.service.price,
            service_duration_at_booking=self.service.duration,
        )

        url = reverse('bookings:booking-detail', args=[late_booking.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        late_booking.refresh_from_db()
        self.assertEqual(late_booking.status, 'confirmed')
        self.assertIn('キャンセル期限を過ぎています', response.data.get('error', ''))
