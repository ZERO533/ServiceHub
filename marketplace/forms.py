from django import forms
from .models import Service


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = (
            "category",
            "title",
            "description",
            "pricing_type",
            "price",
            "minimum_charge",
            "duration_minutes",
            "city",
            "is_active",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}
