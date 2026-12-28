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
            duration_minutes=60,
        )
        self.when = timezone.now() + timedelta(days=2)

    def make_booking(self, customer, scheduled_for):
        return Booking(
            service=self.service,
            customer=customer,
            provider=self.provider,
            scheduled_for=scheduled_for,
            address="1 Main St",
            quoted_price=40,
        )

    def test_provider_time_conflict_is_rejected(self):
        self.make_booking(self.customer, self.when).save()
        other = User.objects.create_user("other", password="safe-password")
        with self.assertRaises(ValidationError):
            self.make_booking(other, self.when).full_clean()

    def test_overlap_starting_during_existing_booking_is_rejected(self):
        self.make_booking(self.customer, self.when).save()
        other = User.objects.create_user("other", password="safe-password")
        with self.assertRaises(ValidationError):
            self.make_booking(other, self.when + timedelta(minutes=30)).full_clean()

    def test_overlap_starting_before_existing_booking_is_rejected(self):
        self.make_booking(self.customer, self.when + timedelta(minutes=30)).save()
        other = User.objects.create_user("other", password="safe-password")
        with self.assertRaises(ValidationError):
            self.make_booking(other, self.when).full_clean()

    def test_back_to_back_bookings_are_allowed(self):
        self.make_booking(self.customer, self.when).save()
        other = User.objects.create_user("other", password="safe-password")
        self.make_booking(other, self.when + timedelta(minutes=60)).full_clean()

    def test_cancelled_booking_does_not_block_time(self):
        cancelled = self.make_booking(self.customer, self.when)
        cancelled.status = Booking.Status.CANCELLED
        cancelled.save()
        other = User.objects.create_user("other", password="safe-password")
        self.make_booking(other, self.when).full_clean()

    def test_customer_cannot_open_provider_booking_action(self):
        booking = self.make_booking(self.customer, self.when)
        booking.save()
        self.client.login(username="customer", password="safe-password")
        response = self.client.post(f"/bookings/{booking.pk}/status/accepted/")
        self.assertEqual(response.status_code, 404)
