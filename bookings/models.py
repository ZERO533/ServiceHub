from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        DECLINED = "declined", "Declined"

    service = models.ForeignKey(
        "marketplace.Service", on_delete=models.PROTECT, related_name="bookings"
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="customer_bookings"
    )
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="provider_bookings"
    )
    scheduled_for = models.DateTimeField()
    address = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    quoted_price = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=24, default="cash_on_service")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-scheduled_for"]
        indexes = [models.Index(fields=["provider", "scheduled_for", "status"])]

    def clean(self):
        errors = {}

        if self.scheduled_for and self.scheduled_for <= timezone.now():
            errors["scheduled_for"] = "Choose a future date and time."

        if self.provider_id and self.service_id and self.scheduled_for:
            proposed_end = self.scheduled_for + timedelta(
                minutes=self.service.duration_minutes
            )
            active_statuses = [self.Status.PENDING, self.Status.ACCEPTED]
            possible_conflicts = Booking.objects.filter(
                provider_id=self.provider_id,
                scheduled_for__lt=proposed_end,
                status__in=active_statuses,
            ).select_related("service")

            if self.pk:
                possible_conflicts = possible_conflicts.exclude(pk=self.pk)

            for existing in possible_conflicts:
                existing_end = existing.scheduled_for + timedelta(
                    minutes=existing.service.duration_minutes
                )
                if existing_end > self.scheduled_for:
                    errors["scheduled_for"] = (
                        "This provider already has a booking during that time."
                    )
                    break

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"#{self.pk} {self.service}"


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class Complaint(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        UNDER_REVIEW = "under_review", "Under review"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="complaints"
    )
    booking = models.ForeignKey(
        Booking, null=True, blank=True, on_delete=models.PROTECT, related_name="complaints"
    )
    order = models.ForeignKey(
        "orders.Order", null=True, blank=True, on_delete=models.PROTECT, related_name="complaints"
    )
    subject = models.CharField(max_length=140)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    admin_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class RefundRequest(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        MERCHANT_REVIEW = "merchant_review", "Merchant review"
        ADMIN_REVIEW = "admin_review", "Admin review"
        NOT_APPROVED = "not_approved", "Not approved"
        RESOLVED = "resolved", "Resolved outside platform"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="refund_requests"
    )
    booking = models.ForeignKey(
        Booking, null=True, blank=True, on_delete=models.PROTECT, related_name="refund_requests"
    )
    order = models.ForeignKey(
        "orders.Order",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="refund_requests",
    )
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    review_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]


class RefundRequestUpdate(models.Model):
    refund_request = models.ForeignKey(
        RefundRequest, on_delete=models.CASCADE, related_name="history"
    )
    status = models.CharField(max_length=20, choices=RefundRequest.Status.choices)
    note = models.TextField(blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
