from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils import timezone
from bookings.models import Notification
from .models import (
    DeliveryPartnerProfile,
    FaceVerification,
    MerchantProfile,
    ProviderProfile,
    User,
    VerificationDocument,
    WorkingHours,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("ServiceHub", {"fields": ("role", "phone", "is_provider_approved")}),
    )
    list_display = ("username", "email", "role", "is_provider_approved", "is_staff")


admin.site.register(ProviderProfile)
admin.site.register(MerchantProfile)
admin.site.register(DeliveryPartnerProfile)
admin.site.register(WorkingHours)


@admin.register(VerificationDocument)
class VerificationDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "document_type",
        "document_number_last4",
        "status",
        "submitted_at",
        "reviewed_at",
    )
    list_filter = ("status", "document_type")
    readonly_fields = ("submitted_at", "reviewed_at")

    def save_model(self, request, obj, form, change):
        previous = (
            VerificationDocument.objects.filter(pk=obj.pk).values_list("status", flat=True).first()
            if change
            else None
        )
        if change and previous != obj.status:
            obj.reviewed_at = timezone.now()
        super().save_model(request, obj, form, change)
        if change and previous != obj.status:
            Notification.objects.create(
                user=obj.user,
                message=f"Your {obj.get_document_type_display()} verification is {obj.get_status_display().lower()}.",
            )


@admin.register(FaceVerification)
class FaceVerificationAdmin(admin.ModelAdmin):
    list_display = ("user", "status", "submitted_at", "reviewed_at")
    list_filter = ("status",)
    readonly_fields = ("submitted_at", "reviewed_at")

    def save_model(self, request, obj, form, change):
        previous = (
            FaceVerification.objects.filter(pk=obj.pk).values_list("status", flat=True).first()
            if change
            else None
        )
        if change and previous != obj.status:
            obj.reviewed_at = timezone.now()
        super().save_model(request, obj, form, change)
        if change and previous != obj.status:
            Notification.objects.create(
                user=obj.user,
                message=f"Your face verification is {obj.get_status_display().lower()}.",
            )


# Register your models here.
