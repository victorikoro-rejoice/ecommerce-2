from django import forms

from .models import Service, WashRecord


class WashRecordForm(forms.ModelForm):
    class Meta:
        model = WashRecord
        fields = ("service", "customer_name", "quantity", "payment_status", "notes")
        widgets = {
            "service": forms.Select(attrs={"class": "form-control"}),
            "customer_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Optional"}
            ),
            "quantity": forms.NumberInput(
                attrs={"class": "form-control", "min": "1", "value": "1"}
            ),
            "payment_status": forms.Select(attrs={"class": "form-control"}),
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": "3",
                    "placeholder": "Optional notes",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(
            is_active=True,
            price__isnull=False,
        )
        self.fields["service"].empty_label = "Choose a service"
