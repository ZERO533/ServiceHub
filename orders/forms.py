from django import forms
from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ("category", "name", "description", "unit_price", "unit_label", "is_available")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class OrderForm(forms.Form):
    delivery_address = forms.CharField(max_length=255)
    delivery_pin_code = forms.CharField(max_length=6, min_length=6)
    notes = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))
    quantity = forms.IntegerField(min_value=1, initial=1)
