
from django import forms

from .models import Order


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "full_name",
            "phone",
            "address",
            "delivery_zone",
            "assembly_required",
            "comment",
        ]

        widgets = {
            "full_name": forms.TextInput(
                attrs={"placeholder": "Иванов Иван Иванович"}
            ),
            "phone": forms.TextInput(
                attrs={"placeholder": "+7 999 123-45-67"}
            ),
            "address": forms.TextInput(
                attrs={"placeholder": "Улица, дом, квартира"}
            ),
            "comment": forms.Textarea(
                attrs={"rows": 3}
            ),
        }
