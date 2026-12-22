from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import (
    DeliveryPartnerProfile,
    FaceVerification,
    MerchantProfile,
    ProviderProfile,
    User,
    VerificationDocument,
    WorkingHours,
)


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "phone", "role")


class ProviderProfileForm(forms.ModelForm):
    class Meta:
        model = ProviderProfile
        fields = ("business_name", "bio", "city", "address", "pin_codes", "service_radius_km")
        widgets = {"bio": forms.Textarea(attrs={"rows": 4})}


class MerchantProfileForm(forms.ModelForm):
    class Meta:
        model = MerchantProfile
        fields = ("store_name", "city", "address", "pin_codes", "is_open")


class DeliveryProfileForm(forms.ModelForm):
    class Meta:
        model = DeliveryPartnerProfile
        fields = ("vehicle_type", "pin_codes", "is_available")


class VerificationDocumentForm(forms.ModelForm):
    class Meta:
        model = VerificationDocument
        fields = ("document_type", "document_number_last4", "document_file")

    def clean_document_number_last4(self):
        value = self.cleaned_data["document_number_last4"].strip()
        if len(value) != 4:
            raise forms.ValidationError("Enter only the final 4 characters.")
        return value

    def clean_document_file(self):
        uploaded = self.cleaned_data["document_file"]
        allowed = {".pdf", ".jpg", ".jpeg", ".png"}
        suffix = "." + uploaded.name.rsplit(".", 1)[-1].lower() if "." in uploaded.name else ""
        if suffix not in allowed:
            raise forms.ValidationError("Upload a PDF, JPG, or PNG document only.")
        if uploaded.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Document must be 5 MB or smaller.")
        return uploaded


class WorkingHoursForm(forms.ModelForm):
    class Meta:
        model = WorkingHours
        fields = ("weekday", "opens_at", "closes_at", "is_available")


class FaceVerificationForm(forms.ModelForm):
    consent_given = forms.BooleanField(
        label="I consent to private processing of this selfie for identity verification."
    )

    class Meta:
        model = FaceVerification
        fields = ("consent_given", "selfie_file", "liveness_video")

    def clean_selfie_file(self):
        return self._validate_upload(
            self.cleaned_data["selfie_file"], {".jpg", ".jpeg", ".png"}, 5, "selfie"
        )

    def clean_liveness_video(self):
        uploaded = self.cleaned_data.get("liveness_video")
        if not uploaded:
            return uploaded
        return self._validate_upload(uploaded, {".mp4", ".mov", ".webm"}, 20, "video")

    @staticmethod
    def _validate_upload(uploaded, allowed, max_mb, label):
        suffix = "." + uploaded.name.rsplit(".", 1)[-1].lower() if "." in uploaded.name else ""
        if suffix not in allowed:
            raise forms.ValidationError(f"Upload a supported {label} file.")
        if uploaded.size > max_mb * 1024 * 1024:
            raise forms.ValidationError(f"{label.title()} must be {max_mb} MB or smaller.")
        return uploaded
