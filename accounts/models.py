from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        PROVIDER = "provider", "Service provider"
        MERCHANT = "merchant", "Merchant"
        DELIVERY = "delivery", "Delivery partner"

    role = models.CharField(max_length=16, choices=Role.choices, default=Role.CUSTOMER)
    phone = models.CharField(max_length=24, blank=True, validators=[MinLengthValidator(7)])
    is_provider_approved = models.BooleanField(default=False)

    @property
    def is_provider(self):
        return self.role == self.Role.PROVIDER

    @property
    def is_merchant(self):
        return self.role == self.Role.MERCHANT

    @property
    def is_delivery_partner(self):
        return self.role == self.Role.DELIVERY

    @property
    def is_verified(self):
        return (
            self.verification_documents.filter(status=VerificationDocument.Status.APPROVED).exists()
            and hasattr(self, "face_verification")
            and self.face_verification.status == FaceVerification.Status.APPROVED
        )


class ProviderProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="provider_profile")
    business_name = models.CharField(max_length=120)
    bio = models.TextField(blank=True)
    city = models.CharField(max_length=80, blank=True)
    address = models.CharField(max_length=255, blank=True)
    pin_codes = models.CharField(
        max_length=400, blank=True, help_text="Comma-separated PIN codes served"
    )
    service_radius_km = models.PositiveIntegerField(default=5)

    def __str__(self):
        return self.business_name


class MerchantProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="merchant_profile")
    store_name = models.CharField(max_length=120)
    city = models.CharField(max_length=80, blank=True)
    address = models.CharField(max_length=255, blank=True)
    pin_codes = models.CharField(max_length=400, blank=True)
    is_open = models.BooleanField(default=True)

    def __str__(self):
        return self.store_name


class DeliveryPartnerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="delivery_profile")
    vehicle_type = models.CharField(max_length=40, blank=True)
    pin_codes = models.CharField(max_length=400, blank=True)
    is_available = models.BooleanField(default=False)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class VerificationDocument(models.Model):
    class DocumentType(models.TextChoices):
        PAN = "pan", "PAN card"
        VOTER = "voter_id", "Voter ID"
        DL = "driving_licence", "Driving licence"
        PASSPORT = "passport", "Passport"
        GST = "gst", "GST certificate"
        OTHER = "other", "Other business document"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="verification_documents")
    document_type = models.CharField(max_length=32, choices=DocumentType.choices)
    document_number_last4 = models.CharField(max_length=4)
    document_file = models.FileField(upload_to="verification/%Y/%m/")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    admin_note = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]


class FaceVerification(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        NEEDS_RESUBMISSION = "needs_resubmission", "Needs resubmission"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="face_verification")
    consent_given = models.BooleanField(default=False)
    selfie_file = models.FileField(upload_to="face-verification/%Y/%m/")
    liveness_video = models.FileField(upload_to="face-verification/%Y/%m/", blank=True)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PENDING)
    admin_note = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "face verification"


class WorkingHours(models.Model):
    provider = models.ForeignKey(
        ProviderProfile, on_delete=models.CASCADE, related_name="working_hours"
    )
    weekday = models.PositiveSmallIntegerField(help_text="0 Monday through 6 Sunday")
    opens_at = models.TimeField()
    closes_at = models.TimeField()
    is_available = models.BooleanField(default=True)

    class Meta:
        unique_together = ("provider", "weekday")


# Create your models here.
