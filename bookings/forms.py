from django import forms
from django.utils import timezone
from .models import Booking
from .models import Complaint, RefundRequest


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("scheduled_for", "address", "notes")
        widgets = {
            "scheduled_for": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_scheduled_for(self):
        value = self.cleaned_data["scheduled_for"]
        if value <= timezone.now():
            raise forms.ValidationError("Choose a future date and time.")
        return value


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ("subject", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}


class RefundRequestForm(forms.ModelForm):
    class Meta:
        model = RefundRequest
        fields = ("reason",)
        widgets = {"reason": forms.Textarea(attrs={"rows": 5})}
