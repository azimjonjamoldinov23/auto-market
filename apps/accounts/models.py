from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.core.validators import validate_image_file


class User(AbstractUser):
    """Custom user model for AUTO MARKET customers and admins."""

    phone = models.CharField("Telefon raqami", max_length=25, blank=True, db_index=True)
    region = models.CharField("Viloyat / Shahar", max_length=120, blank=True)
    address = models.TextField("Manzil", blank=True)
    profile_image = models.ImageField(
        "Profil rasmi", upload_to="profiles/", blank=True, null=True,
        validators=[validate_image_file],
    )
    is_demo = models.BooleanField("Demo foydalanuvchi", default=False)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ["-date_joined"]

    def __str__(self):
        full = self.get_full_name().strip()
        return full if full else self.username

    @property
    def display_name(self):
        full = self.get_full_name().strip()
        return full if full else self.username
