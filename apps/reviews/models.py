from decimal import Decimal
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count
from apps.catalog.models import Product


class Review(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="reviews", verbose_name="Mahsulot"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
        verbose_name="Foydalanuvchi",
    )
    author_name = models.CharField("Ism", max_length=120)
    rating = models.PositiveSmallIntegerField(
        "Baho (1-5)",
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5,
    )
    comment = models.TextField("Sharh matni")
    is_approved = models.BooleanField("Tasdiqlangan", default=True, db_index=True)
    is_verified = models.BooleanField("Tasdiqlangan xarid", default=False)
    is_demo = models.BooleanField("Demo ma'lumot", default=False)
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Sharh"
        verbose_name_plural = "Sharhlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author_name} — {self.product.name} ({self.rating}★)"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.recalculate_product_rating(self.product)

    def delete(self, *args, **kwargs):
        product = self.product
        super().delete(*args, **kwargs)
        self.recalculate_product_rating(product)

    @staticmethod
    def recalculate_product_rating(product):
        agg = product.reviews.filter(is_approved=True).aggregate(
            avg=Avg("rating"), cnt=Count("id")
        )
        avg_val = agg["avg"] or 0
        cnt_val = agg["cnt"] or 0
        product.rating = Decimal(str(round(float(avg_val), 1)))
        product.reviews_count = cnt_val
        product.save(update_fields=["rating", "reviews_count"])
