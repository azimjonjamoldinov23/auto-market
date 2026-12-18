from django import forms
from .models import DeliveryRegion, Order


class CheckoutForm(forms.ModelForm):
    region = forms.ModelChoiceField(
        queryset=DeliveryRegion.objects.filter(is_active=True),
        label="Viloyat yoki shahar",
        empty_label="Hududni tanlang",
        required=True,
        widget=forms.Select(attrs={"class": "form-input", "id": "id_region"}),
    )

    class Meta:
        model = Order
        fields = ("full_name", "phone", "region", "address", "comment", "payment_method")
        labels = {
            "full_name": "Ism va familiya",
            "phone": "Telefon raqami",
            "address": "To'liq manzil",
            "comment": "Buyurtma uchun izoh (ixtiyoriy)",
            "payment_method": "To'lov usuli",
        }
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Masalan: Azimjon Karimov"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "+998 90 123 45 67"}),
            "address": forms.Textarea(attrs={"class": "form-input", "rows": 3, "placeholder": "Tuman, ko'cha, uy raqami, mo'ljal"}),
            "comment": forms.Textarea(attrs={"class": "form-input", "rows": 2, "placeholder": "Masalan: Yetkazishdan oldin qo'ng'iroq qiling"}),
            "payment_method": forms.RadioSelect(attrs={"class": "payment-radio"}),
        }
