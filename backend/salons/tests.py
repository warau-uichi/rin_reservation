from django.test import TestCase
from datetime import date, time
from django.utils import timezone

from .models import Salon, TimeSlotSettings


class SalonModelTests(TestCase):
    def test_default_salon_created(self):
        self.assertTrue(Salon.objects.filter(name='デフォルトサロン').exists())

    def test_str_returns_name(self):
        salon = Salon.objects.create(name='テストサロン')
        self.assertEqual(str(salon), 'テストサロン')


class TimeSlotSettingsTests(TestCase):
    def setUp(self):
        self.salon = Salon.objects.create(name='テストサロン')

    def test_create_timeslotsettings(self):
        ts = TimeSlotSettings.objects.create(
            salon=self.salon,
            slot_duration_minutes=45,
            business_start_time=time(8, 0),
            business_end_time=time(20, 0),
            effective_from=date.today(),
            is_active=True,
        )
        self.assertEqual(ts.salon, self.salon)
        self.assertEqual(ts.slot_duration_minutes, 45)
        self.assertEqual(ts.effective_from, date.today())
