from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        label="Bahoyingiz",
        choices=[(5, "5 — A'lo"), (4, "4 — Yaxshi"), (3, "3 — Qoniqarli"), (2, "2 — O'rtacha"), (1, "1 — Yomon")],
        initial=5,
        widget=forms.Select(attrs={"class": "form-input"}),
    )

    class Meta:
        model = Review
        fields = ("author_name", "rating", "comment")
        labels = {
            "author_name": "Ismingiz",
            "comment": "Sharhingiz",
        }
        widgets = {
            "author_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Ismingiz"}),
            "comment": forms.Textarea(attrs={"class": "form-input", "rows": 3, "placeholder": "Mahsulot sifati va yetkazish haqida fikringiz..."}),
        }
