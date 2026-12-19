from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Product


class SignUpForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = get_user_model()
        fields = ("username", "email")


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=255, label="Full name")
    email = forms.EmailField()
    phone = forms.CharField(max_length=32)
    shipping_address = forms.CharField(
        max_length=255,
        label="Delivery address",
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    city = forms.CharField(max_length=100)
    postal_code = forms.CharField(max_length=20, required=False)


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "description", "price", "quantity", "color", "image"]
        labels = {
            "price": "Price (NGN)",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Product name"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "Describe this product"}),
            "price": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "quantity": forms.NumberInput(attrs={"min": "0"}),
            "color": forms.TextInput(attrs={"placeholder": "Color"}),
        }
