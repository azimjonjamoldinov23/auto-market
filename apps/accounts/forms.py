from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        label="Ismingiz",
        max_length=80,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-input", "placeholder": "Masalan: Azimjon"}),
    )
    last_name = forms.CharField(
        label="Familiyangiz",
        max_length=80,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-input", "placeholder": "Familiyangiz"}),
    )
    phone = forms.CharField(
        label="Telefon raqami",
        max_length=25,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-input", "placeholder": "+998 90 123 45 67"}),
    )
    email = forms.EmailField(
        label="Email (ixtiyoriy)",
        required=False,
        widget=forms.EmailInput(attrs={"class": "form-input", "placeholder": "email@example.com"}),
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "phone", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Login (username)"
        self.fields["username"].widget.attrs.update({"class": "form-input", "placeholder": "Foydalanuvchi nomi"})
        self.fields["password1"].label = "Parol"
        self.fields["password1"].help_text = "Kamida 6 ta belgi — istalgan qulay parol qo'yishingiz mumkin."
        self.fields["password1"].widget.attrs.update({"class": "form-input", "placeholder": "Kamida 6 ta belgi"})
        self.fields["password2"].label = "Parolni tasdiqlang"
        self.fields["password2"].widget.attrs.update({"class": "form-input", "placeholder": "Parolni qayta kiriting"})


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Login",
        widget=forms.TextInput(attrs={"class": "form-input", "placeholder": "Foydalanuvchi nomi", "autofocus": True}),
    )
    password = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(attrs={"class": "form-input", "placeholder": "Parolingiz"}),
    )


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "region", "address", "profile_image")
        labels = {
            "first_name": "Ism",
            "last_name": "Familiya",
            "email": "Email",
            "phone": "Telefon raqami",
            "region": "Viloyat / Shahar",
            "address": "Yetkazish manzili",
            "profile_image": "Profil rasmi",
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-input"}),
            "last_name": forms.TextInput(attrs={"class": "form-input"}),
            "email": forms.EmailInput(attrs={"class": "form-input"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "+998 90 123 45 67"}),
            "region": forms.TextInput(attrs={"class": "form-input", "placeholder": "Masalan: Toshkent shahri"}),
            "address": forms.Textarea(attrs={"class": "form-input", "rows": 3, "placeholder": "Ko'cha, uy, xonadon"}),
            "profile_image": forms.FileInput(attrs={"accept": ".jpg,.jpeg,.png,.webp", "aria-label": "Surat yuklash"}),
        }
