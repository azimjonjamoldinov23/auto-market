from decimal import Decimal
from django.conf import settings
from django.db import models
from apps.catalog.models import Product
from apps.coupons.models import Coupon


class Cart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cart",
        null=True,
        blank=True,
        verbose_name="Foydalanuvchi",
    )
    session_key = models.CharField(
        "Session kaliti",
        max_length=64,
        null=True,
        blank=True,
        unique=True,
        db_index=True,
    )
    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="carts",
        verbose_name="Kupon",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Savatcha"
        verbose_name_plural = "Savatchalar"

    def __str__(self):
        if self.user:
            return f"Savatcha: {self.user.username}"
        return f"Mehmon savatchasi: {self.session_key}"

    @property
    def total_items(self) -> int:
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self) -> Decimal:
        total = Decimal("0")
        for item in self.items.select_related("product"):
            total += item.line_total
        return total

    @property
    def product_savings(self) -> Decimal:
        saved = Decimal("0")
        for item in self.items.select_related("product"):
            if item.product.has_discount:
                saved += (item.product.price - item.product.final_price) * item.quantity
        return saved

    @property
    def coupon_discount(self) -> Decimal:
        if not self.coupon:
            return Decimal("0")
        valid, _ = self.coupon.is_valid_for(self.subtotal)
        if not valid:
            return Decimal("0")
        return self.coupon.calculate_discount(self.subtotal)

    @property
    def total(self) -> Decimal:
        result = self.subtotal - self.coupon_discount
        return max(result, Decimal("0"))


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart, on_delete=models.CASCADE, related_name="items", verbose_name="Savatcha"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="cart_items", verbose_name="Mahsulot"
    )
    quantity = models.PositiveIntegerField("Miqdor", default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Savatcha elementi"
        verbose_name_plural = "Savatcha elementlari"
        unique_together = [("cart", "product")]
        ordering = ["added_at"]

    def __str__(self):
        return f"{self.product.name} × {self.quantity}"

    @property
    def unit_price(self) -> Decimal:
        return self.product.final_price

    @property
    def line_total(self) -> Decimal:
        return self.product.final_price * self.quantity
