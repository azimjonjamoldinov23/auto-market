from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    TYPE_PERCENT = "percent"
    TYPE_FIXED = "fixed"
    TYPE_CHOICES = [
        (TYPE_PERCENT, "Foiz (%)"),
        (TYPE_FIXED, "Aniq summa (so'm)"),
    ]

    code = models.CharField("Kupon kodi", max_length=40, unique=True, db_index=True)
    description = models.CharField("Tavsif", max_length=200, blank=True)
    discount_type = models.CharField(
        "Chegirma turi", max_length=12, choices=TYPE_CHOICES, default=TYPE_PERCENT
    )
    value = models.DecimalField(
        "Qiymat",
        max_digits=12,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("1"))],
    )
    min_order_amount = models.DecimalField(
        "Minimal buyurtma summasi",
        max_digits=12,
        decimal_places=0,
        default=Decimal("0"),
    )
    max_discount_amount = models.DecimalField(
        "Maksimal chegirma summasi",
        max_digits=12,
        decimal_places=0,
        blank=True,
        null=True,
    )
    valid_from = models.DateTimeField("Boshlanish sanasi", default=timezone.now)
    valid_until = models.DateTimeField("Tugash sanasi", blank=True, null=True)
    usage_limit = models.PositiveIntegerField(
        "Foydalanish limiti (0 = cheksiz)", default=0
    )
    used_count = models.PositiveIntegerField("Ishlatilgan soni", default=0)
    is_active = models.BooleanField("Faol", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Kupon"
        verbose_name_plural = "Kuponlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.code} ({self.get_discount_type_display()}: {self.value})"

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def is_valid_for(self, subtotal: Decimal) -> tuple[bool, str]:
        now = timezone.now()
        if not self.is_active:
            return False, "Bu kupon faol emas."
        if self.valid_from and now < self.valid_from:
            return False, "Bu kupon hali kuchga kirmagan."
        if self.valid_until and now > self.valid_until:
            return False, "Bu kuponning amal qilish muddati tugagan."
        if self.usage_limit > 0 and self.used_count >= self.usage_limit:
            return False, "Bu kuponning foydalanish limiti tugagan."
        if subtotal < self.min_order_amount:
            min_fmt = f"{int(self.min_order_amount):,}".replace(",", " ")
            return False, f"Minimal buyurtma summasi: {min_fmt} so'm."
        return True, "Kupon muvaffaqiyatli qo'llanildi!"

    def calculate_discount(self, subtotal: Decimal) -> Decimal:
        if self.discount_type == self.TYPE_PERCENT:
            discount = (subtotal * self.value) / Decimal("100")
            if self.max_discount_amount is not None:
                discount = min(discount, self.max_discount_amount)
        else:
            discount = min(self.value, subtotal)
        return Decimal(int(discount))
