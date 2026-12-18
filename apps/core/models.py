from decimal import Decimal
from django.db import models
from apps.core.validators import validate_image_file


class SiteSettings(models.Model):
    site_name = models.CharField("Sayt nomi", max_length=80, default="AUTO MARKET")
    tagline = models.CharField(
        "Shior", max_length=160, default="Sodda foydalanish. Premium ko'rinish."
    )
    hero_title = models.CharField(
        "Hero sarlavha",
        max_length=160,
        default="Avtomobilingiz uchun original ehtiyot qismlar",
    )
    hero_subtitle = models.TextField(
        "Hero tavsifi",
        default="Ishonchli brendlar, aniq katalog, tezkor yetkazib berish va kafolatli sifat — barchasi bitta platformada.",
    )
    seo_description = models.CharField(
        "SEO tavsifi",
        max_length=255,
        default="AUTO MARKET — avtomobil ehtiyot qismlari va aksessuarlari internet-do'koni. Dvigatel, tormoz, moy, filtr, shina va boshqalar.",
    )
    footer_about = models.TextField(
        "Footer tavsifi",
        default="AUTO MARKET — avtomobil egalari va ustaxonalar uchun sifatli ehtiyot qismlar, moylar, akkumulyatorlar va aksessuarlar onlayn do'koni.",
    )
    free_delivery_threshold = models.DecimalField(
        "Bepul yetkazish chegarasi (so'm)",
        max_digits=14,
        decimal_places=0,
        default=Decimal("1000000"),
    )
    currency_label = models.CharField("Valyuta belgisi", max_length=20, default="so'm")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Sayt sozlamalari"
        verbose_name_plural = "Sayt sozlamalari"

    def __str__(self):
        return self.site_name

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class ContactInfo(models.Model):
    phone = models.CharField(
        "Asosiy telefon", max_length=40, blank=True, default="",
        help_text="Admin paneldan o'zgartirish mumkin",
    )
    secondary_phone = models.CharField("Qo'shimcha telefon", max_length=40, blank=True, default="")
    telegram = models.CharField("Telegram (@username yoki havola)", max_length=160, blank=True, default="")
    instagram = models.CharField("Instagram (@username yoki havola)", max_length=160, blank=True, default="")
    email = models.EmailField("Email manzili", blank=True, default="")
    address = models.CharField("Do'kon manzili", max_length=255, blank=True, default="")
    working_hours = models.CharField("Ish vaqti", max_length=120, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Aloqa ma'lumotlari"
        verbose_name_plural = "Aloqa ma'lumotlari"

    def __str__(self):
        return "Aloqa ma'lumotlari"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def telegram_url(self):
        val = (self.telegram or "").strip()
        if not val:
            return ""
        if val.startswith("http"):
            return val
        return f"https://t.me/{val.lstrip('@')}"

    @property
    def instagram_url(self):
        val = (self.instagram or "").strip()
        if not val:
            return ""
        if val.startswith("http"):
            return val
        return f"https://instagram.com/{val.lstrip('@')}"


class Banner(models.Model):
    POS_HERO = "hero"
    POS_PROMO = "promo"
    POS_CHOICES = [
        (POS_HERO, "Asosiy Hero banner"),
        (POS_PROMO, "Promo banner"),
    ]

    title = models.CharField("Sarlavha", max_length=160)
    subtitle = models.CharField("Qisqa tavsif", max_length=280, blank=True)
    badge_text = models.CharField("Belgi matni (Badge)", max_length=60, blank=True)
    image = models.ImageField(
        "Banner rasmi",
        upload_to="banners/",
        validators=[validate_image_file],
    )
    cta_text = models.CharField("Tugma matni", max_length=60, default="Katalogga o'tish")
    cta_url = models.CharField("Tugma havolasi", max_length=255, default="/catalog/")
    position = models.CharField("Joylashuv", max_length=20, choices=POS_CHOICES, default=POS_HERO)
    sort_order = models.PositiveIntegerField("Tartib", default=0)
    is_active = models.BooleanField("Faol", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Banner"
        verbose_name_plural = "Bannerlar"
        ordering = ["position", "sort_order", "-created_at"]

    def __str__(self):
        return f"{self.title} ({self.get_position_display()})"


class FAQ(models.Model):
    question = models.CharField("Savol", max_length=255)
    answer = models.TextField("Javob")
    sort_order = models.PositiveIntegerField("Tartib", default=0)
    is_active = models.BooleanField("Faol", default=True)

    class Meta:
        verbose_name = "Ko'p beriladigan savol (FAQ)"
        verbose_name_plural = "Ko'p beriladigan savollar (FAQ)"
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.question


class ContactMessage(models.Model):
    full_name = models.CharField("Ism", max_length=140)
    phone = models.CharField("Telefon", max_length=40)
    email = models.EmailField("Email", blank=True)
    subject = models.CharField("Mavzu", max_length=160, blank=True)
    message = models.TextField("Xabar")
    is_read = models.BooleanField("O'qilgan", default=False)
    created_at = models.DateTimeField("Yuborilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Murojaat"
        verbose_name_plural = "Murojaatlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} — {self.subject or 'Xabar'}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField("Email", unique=True)
    is_active = models.BooleanField("Faol", default=True)
    created_at = models.DateTimeField("Obuna sanasi", auto_now_add=True)

    class Meta:
        verbose_name = "Yangilik obunachisi"
        verbose_name_plural = "Yangilik obunachilari"
        ordering = ["-created_at"]

    def __str__(self):
        return self.email
