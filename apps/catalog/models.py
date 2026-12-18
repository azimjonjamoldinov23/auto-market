from decimal import Decimal
from datetime import date
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from apps.core.validators import validate_image_file


class Category(models.Model):
    name = models.CharField("Kategoriya nomi", max_length=120, unique=True)
    slug = models.SlugField("Slug", max_length=140, unique=True, db_index=True)
    description = models.TextField("Tavsif", blank=True)
    image = models.ImageField(
        "Rasm",
        upload_to="categories/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    sort_order = models.PositiveIntegerField("Tartib raqami", default=0)
    is_active = models.BooleanField("Faol", default=True, db_index=True)
    is_featured = models.BooleanField("Bosh sahifada ko'rsatish", default=True)
    is_demo = models.BooleanField("Demo ma'lumot", default=False)
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("catalog:category_detail", kwargs={"category_slug": self.slug})


class Brand(models.Model):
    name = models.CharField("Brend nomi", max_length=100, unique=True)
    slug = models.SlugField("Slug", max_length=120, unique=True, db_index=True)
    country = models.CharField("Davlat", max_length=80, blank=True)
    description = models.TextField("Tavsif", blank=True)
    logo_text = models.CharField("Logotip qisqartmasi", max_length=32, blank=True)
    is_featured = models.BooleanField("Mashhur brend", default=True)
    is_active = models.BooleanField("Faol", default=True)
    is_demo = models.BooleanField("Demo ma'lumot", default=False)

    class Meta:
        verbose_name = "Brend"
        verbose_name_plural = "Brendlar"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.logo_text:
            self.logo_text = self.name.upper()
        super().save(*args, **kwargs)


class CarModel(models.Model):
    make = models.CharField("Avtomobil markasi", max_length=80, db_index=True)
    model_name = models.CharField("Model", max_length=100, db_index=True)
    slug = models.SlugField("Slug", max_length=190, unique=True)
    year_range = models.CharField("Ishlab chiqarilgan yillar", max_length=40, blank=True)

    class Meta:
        verbose_name = "Avtomobil modeli"
        verbose_name_plural = "Avtomobil modellari"
        ordering = ["make", "model_name"]
        unique_together = [("make", "model_name")]

    def __str__(self):
        if self.year_range:
            return f"{self.make} {self.model_name} ({self.year_range})"
        return f"{self.make} {self.model_name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.make}-{self.model_name}")
        super().save(*args, **kwargs)


class Product(models.Model):
    STATUS_ACTIVE = "active"
    STATUS_OUT = "out_of_stock"
    STATUS_DRAFT = "draft"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Sotuvda mavjud"),
        (STATUS_OUT, "Tugagan"),
        (STATUS_DRAFT, "Qoralama"),
    ]

    name = models.CharField("Mahsulot nomi", max_length=220, db_index=True)
    slug = models.SlugField("Slug", max_length=240, unique=True, db_index=True)
    sku = models.CharField("SKU (Artikul)", max_length=64, unique=True, db_index=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Kategoriya",
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Brend",
    )
    compatible_models = models.ManyToManyField(
        CarModel,
        blank=True,
        related_name="products",
        verbose_name="Mos avtomobil modellari",
    )
    compatibility_text = models.CharField(
        "Mos avtomobillar (qidiruv uchun)",
        max_length=400,
        blank=True,
        db_index=True,
    )
    short_description = models.CharField("Qisqa tavsif", max_length=320, blank=True)
    description = models.TextField("To'liq tavsif")
    specifications = models.JSONField("Texnik xususiyatlar", default=dict, blank=True)

    price = models.DecimalField(
        "Asl narxi (so'm)",
        max_digits=12,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
        db_index=True,
    )
    discount_price = models.DecimalField(
        "Chegirmali narxi (so'm)",
        max_digits=12,
        decimal_places=0,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0"))],
        db_index=True,
    )

    stock = models.PositiveIntegerField("Ombor miqdori", default=0, db_index=True)
    status = models.CharField(
        "Holati",
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
        db_index=True,
    )
    image = models.ImageField(
        "Asosiy rasm",
        upload_to="products/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )

    rating = models.DecimalField("Reyting", max_digits=3, decimal_places=1, default=Decimal("0.0"))
    reviews_count = models.PositiveIntegerField("Sharhlar soni", default=0)
    sold_count = models.PositiveIntegerField("Sotilgan soni", default=0, db_index=True)
    views_count = models.PositiveIntegerField("Ko'rilgan soni", default=0)

    is_active = models.BooleanField("Saytda ko'rsatish", default=True, db_index=True)
    is_featured = models.BooleanField("Mashhur mahsulot", default=False, db_index=True)
    is_new = models.BooleanField("Yangi mahsulot", default=False, db_index=True)
    is_bestseller = models.BooleanField("Eng ko'p sotilgan", default=False, db_index=True)
    is_demo = models.BooleanField("Demo ma'lumot", default=False, db_index=True)

    created_at = models.DateTimeField("Qo'shilgan sana", auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "category"]),
            models.Index(fields=["is_active", "brand"]),
            models.Index(fields=["is_active", "-sold_count"]),
            models.Index(fields=["is_active", "price"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.sku})"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.name}-{self.sku}")[:220]
            self.slug = base_slug
        if self.discount_price is not None and self.discount_price >= self.price:
            self.discount_price = None
        if self.stock == 0 and self.status == self.STATUS_ACTIVE:
            self.status = self.STATUS_OUT
        elif self.stock > 0 and self.status == self.STATUS_OUT:
            self.status = self.STATUS_ACTIVE
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("catalog:product_detail", kwargs={"slug": self.slug})

    @property
    def final_price(self):
        prices = [self.price]
        if self.discount_price is not None and self.discount_price < self.price:
            prices.append(self.discount_price)
        promo_today = timezone.localdate()
        if date(2026, 12, 18) <= promo_today < date(2027, 1, 1):
            prices.append(self.price * Decimal("0.50"))
        return min(prices)

    @property
    def has_discount(self):
        return self.final_price < self.price

    @property
    def is_new_year_sale(self):
        today = timezone.localdate()
        return date(2026, 12, 18) <= today < date(2027, 1, 1)

    @property
    def discount_percent(self):
        if not self.has_discount or self.price <= 0:
            return 0
        diff = self.price - self.final_price
        return int(round((diff / self.price) * 100))

    @property
    def in_stock(self):
        return self.stock > 0 and self.status != self.STATUS_OUT

    @property
    def display_rating(self):
        return float(self.rating or 0)


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="gallery",
        verbose_name="Mahsulot",
    )
    image = models.ImageField(
        "Qo'shimcha rasm",
        upload_to="products/gallery/",
        validators=[validate_image_file],
    )
    alt_text = models.CharField("Alt matni", max_length=200, blank=True)
    sort_order = models.PositiveIntegerField("Tartib", default=0)

    class Meta:
        verbose_name = "Mahsulot rasmi"
        verbose_name_plural = "Mahsulot rasmlari"
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.product.name} — rasm #{self.sort_order}"
