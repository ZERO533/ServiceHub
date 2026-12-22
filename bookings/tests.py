from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from accounts.models import User
from marketplace.models import Category, Service
from .models import Booking


class BookingRulesTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user("customer", password="safe-password")
        self.provider = User.objects.create_user(
            "provider", password="safe-password", role="provider"
        )
        category = Category.objects.create(name="Cleaning", slug="cleaning")
        self.service = Service.objects.create(
            provider=self.provider,
            category=category,
            title="Home clean",
            description="A careful clean.",
            price=40,
            city="Springfield",
        )
        self.when = timezone.now() + timedelta(days=2)

    def test_provider_time_conflict_is_rejected(self):
        Booking.objects.create(
            service=self.service,
            customer=self.customer,
            provider=self.provider,
            scheduled_for=self.when,
            address="1 Main St",
            quoted_price=40,
        )
        other = User.objects.create_user("other", password="safe-password")
        duplicate = Booking(
            service=self.service,
            customer=other,
            provider=self.provider,
            scheduled_for=self.when,
            address="2 Main St",
            quoted_price=40,
        )
        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_customer_cannot_open_provider_booking_action(self):
        booking = Booking.objects.create(
            service=self.service,
            customer=self.customer,
            provider=self.provider,
            scheduled_for=self.when,
            address="1 Main St",
            quoted_price=40,
        )
        self.client.login(username="customer", password="safe-password")
        response = self.client.post(f"/bookings/{booking.pk}/status/accepted/")
        self.assertEqual(response.status_code, 404)
