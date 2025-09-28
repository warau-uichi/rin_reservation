from django.test import TestCase
from .models import Salon


class SalonModelTests(TestCase):
    def test_default_salon_created(self):
        self.assertTrue(Salon.objects.filter(name='デフォルトサロン').exists())

    def test_str_returns_name(self):
        salon = Salon.objects.create(name='テストサロン')
        self.assertEqual(str(salon), 'テストサロン')
