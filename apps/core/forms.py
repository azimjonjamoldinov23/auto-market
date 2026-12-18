from django import forms
from .models import ContactMessage, NewsletterSubscriber


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("full_name", "phone", "email", "subject", "message")
        labels = {
            "full_name": "Ismingiz",
            "phone": "Telefon raqami",
            "email": "Email (ixtiyoriy)",
            "subject": "Mavzu",
            "message": "Xabar matni",
        }
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Ismingizni kiriting"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "+998 90 123 45 67"}),
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "email@example.com"}),
            "subject": forms.TextInput(attrs={"class": "form-input", "placeholder": "Qism bo'yicha savol / Hamkorlik"}),
            "message": forms.Textarea(attrs={"class": "form-input", "rows": 4, "placeholder": "Avtomobil modeli, yili va kerakli qism haqida yozing..."}),
        }


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ("email",)
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "Email manzilingizni kiriting"}),
        }
