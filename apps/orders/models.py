import secrets
from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.catalog.models import Product
from apps.coupons.models import Coupon


class DeliveryRegion(models.Model):
    name = models.CharField("Viloyat / Shahar", max_length=120, unique=True)
    delivery_fee = models.DecimalField(
        "Yetkazish narxi (so'm)", max_digits=12, decimal_places=0, default=Decimal("30000")
    )
    estimated_days = models.CharField("Taxminiy muddat", max_length=60, default="1-2 ish kuni")
    sort_order = models.PositiveIntegerField("Tartib", default=0)
    is_active = models.BooleanField("Faol", default=True)

    class Meta:
        verbose_name = "Yetkazish hududi"
        verbose_name_plural = "Yetkazish hududlari"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_NEW = "new"
    STATUS_CONFIRMED = "confirmed"
    STATUS_PREPARING = "preparing"
    STATUS_SHIPPING = "shipping"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_NEW, "Yangi"),
        (STATUS_CONFIRMED, "Qabul qilindi"),
        (STATUS_PREPARING, "Tayyorlanmoqda"),
        (STATUS_SHIPPING, "Yetkazilmoqda"),
        (STATUS_DELIVERED, "Yetkazildi"),
        (STATUS_CANCELLED, "Bekor qilindi"),
    ]

    PAYMENT_CASH = "cash"
    PAYMENT_ON_DELIVERY = "on_delivery"
    PAYMENT_ONLINE = "online"
    PAYMENT_CHOICES = [
        (PAYMENT_CASH, "Naqd pul"),
        (PAYMENT_ON_DELIVERY, "Yetkazilganda to'lash (Karta / Naqd)"),
        (PAYMENT_ONLINE, "Onlayn to'lov (Payme / Click — tez kunda)"),
    ]

    order_number = models.CharField(
        "Buyurtma raqami", max_length=32, unique=True, db_index=True, editable=False
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Foydalanuvchi",
    )
    full_name = models.CharField("Mijoz ismi", max_length=150)
    phone = models.CharField("Telefon raqami", max_length=30, db_index=True)
    region = models.ForeignKey(
        DeliveryRegion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Hudud",
    )
    region_name = models.CharField("Viloyat / Shahar", max_length=120)
    address = models.TextField("Yetkazish manzili")
    comment = models.TextField("Izoh", blank=True)

    payment_method = models.CharField(
        "To'lov usuli", max_length=20, choices=PAYMENT_CHOICES, default=PAYMENT_ON_DELIVERY
    )
    status = models.CharField(
        "Buyurtma holati", max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW, db_index=True
    )

    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Kupon",
    )
    coupon_code = models.CharField("Kupon kodi", max_length=40, blank=True)

    subtotal = models.DecimalField("Mahsulotlar summasi", max_digits=14, decimal_places=0, default=Decimal("0"))
    discount_amount = models.DecimalField("Chegirma", max_digits=14, decimal_places=0, default=Decimal("0"))
    delivery_fee = models.DecimalField("Yetkazish narxi", max_digits=14, decimal_places=0, default=Decimal("0"))
    total = models.DecimalField("Jami summa", max_digits=14, decimal_places=0, default=Decimal("0"))

    admin_note = models.TextField("Admin izohi", blank=True)
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.order_number} — {self.full_name}"

    @classmethod
    def generate_order_number(cls):
        prefix = getattr(settings, "ORDER_NUMBER_PREFIX", "AM")
        date_part = timezone.localdate().strftime("%y%m%d")
        for _ in range(10):
            token = secrets.token_hex(2).upper()
            candidate = f"{prefix}-{date_part}-{token}"
            if not cls.objects.filter(order_number=candidate).exists():
                return candidate
        return f"{prefix}-{date_part}-{secrets.token_hex(4).upper()}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)

    @property
    def status_badge_class(self):
        mapping = {
            self.STATUS_NEW: "badge-info",
            self.STATUS_CONFIRMED: "badge-accent",
            self.STATUS_PREPARING: "badge-warning",
            self.STATUS_SHIPPING: "badge-accent",
            self.STATUS_DELIVERED: "badge-success",
            self.STATUS_CANCELLED: "badge-error",
        }
        return mapping.get(self.status, "badge-neutral")


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", verbose_name="Buyurtma"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
        verbose_name="Mahsulot",
    )
    product_name = models.CharField("Mahsulot nomi", max_length=220)
    product_sku = models.CharField("SKU", max_length=64)
    unit_price = models.DecimalField("Birlik narxi", max_digits=14, decimal_places=0)
    quantity = models.PositiveIntegerField("Miqdor")
    line_total = models.DecimalField("Jami", max_digits=14, decimal_places=0)

    class Meta:
        verbose_name = "Buyurtma elementi"
        verbose_name_plural = "Buyurtma elementlari"

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"
