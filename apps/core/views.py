from django.conf import settings
from django.contrib import messages
from django.db.models import Count, F, Q
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.catalog.models import Brand, Category, Product
from apps.orders.models import DeliveryRegion
from apps.reviews.models import Review
from .forms import ContactForm, NewsletterForm
from .models import Banner, FAQ, NewsletterSubscriber


def home_view(request):
    hero_banner = Banner.objects.filter(position=Banner.POS_HERO, is_active=True).first()
    promo_banners = Banner.objects.filter(position=Banner.POS_PROMO, is_active=True)[:2]

    categories = (
        Category.objects.filter(is_active=True, is_featured=True)
        .annotate(active_count=Count("products", filter=Q(products__is_active=True)))
        .order_by("sort_order", "name")[:16]
    )

    base_qs = Product.objects.filter(is_active=True).select_related("category", "brand")
    featured_products = base_qs.filter(is_featured=True).order_by("-rating", "-sold_count")[:8]
    new_products = base_qs.filter(is_new=True).order_by("-created_at")[:8]
    sale_products = base_qs.filter(
        discount_price__isnull=False, discount_price__lt=F("price")
    ).order_by("-sold_count")[:8]
    bestseller_products = base_qs.filter(is_bestseller=True).order_by("-sold_count")[:8]

    brands = Brand.objects.filter(is_active=True, is_featured=True).order_by("name")[:15]
    testimonials = Review.objects.filter(is_approved=True, rating__gte=4).select_related("product")[:6]
    faqs = FAQ.objects.filter(is_active=True)[:6]

    stats = {
        "products_count": base_qs.count(),
        "brands_count": Brand.objects.filter(is_active=True).count(),
        "categories_count": Category.objects.filter(is_active=True).count(),
    }

    return render(
        request,
        "home/index.html",
        {
            "hero_banner": hero_banner,
            "promo_banners": promo_banners,
            "categories": categories,
            "featured_products": featured_products,
            "new_products": new_products,
            "sale_products": sale_products,
            "bestseller_products": bestseller_products,
            "brands": brands,
            "testimonials": testimonials,
            "faqs": faqs,
            "stats": stats,
            "newsletter_form": NewsletterForm(),
        },
    )


def about_view(request):
    stats = {
        "products_count": Product.objects.filter(is_active=True).count(),
        "brands_count": Brand.objects.filter(is_active=True).count(),
        "categories_count": Category.objects.filter(is_active=True).count(),
        "regions_count": DeliveryRegion.objects.filter(is_active=True).count(),
    }
    return render(request, "pages/about.html", {"stats": stats})


def contact_view(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request, "Murojaatingiz qabul qilindi! Tez orada mutaxassislarimiz siz bilan bog'lanishadi."
            )
            return redirect("core:contact")
        messages.error(request, "Iltimos, barcha majburiy maydonlarni to'g'ri to'ldiring.")
    else:
        form = ContactForm()
    return render(request, "pages/contact.html", {"form": form})


def faq_view(request):
    faqs = FAQ.objects.filter(is_active=True)
    return render(request, "pages/faq.html", {"faqs": faqs})


def delivery_view(request):
    regions = DeliveryRegion.objects.filter(is_active=True)
    return render(request, "pages/delivery.html", {"regions": regions})


def payment_view(request):
    return render(request, "pages/payment.html")


def privacy_view(request):
    return render(request, "pages/privacy.html")


def terms_view(request):
    return render(request, "pages/terms.html")


@require_POST
def newsletter_subscribe_view(request):
    email = (request.POST.get("email") or "").strip().lower()
    if not email or "@" not in email:
        messages.error(request, "Iltimos, to'g'ri email manzil kiriting.")
        return redirect(request.META.get("HTTP_REFERER") or "core:home")
    sub, created = NewsletterSubscriber.objects.get_or_create(
        email=email, defaults={"is_active": True}
    )
    if created:
        messages.success(request, "Yangiliklar va chegirmalarga muvaffaqiyatli obuna bo'ldingiz!")
    elif not sub.is_active:
        sub.is_active = True
        sub.save(update_fields=["is_active"])
        messages.success(request, "Obunangiz qayta faollashtirildi!")
    else:
        messages.info(request, "Bu email manzili allaqachon obuna bo'lgan.")
    return redirect(request.META.get("HTTP_REFERER") or "core:home")


def robots_txt_view(request):
    site_url = getattr(settings, "SITE_URL", "http://127.0.0.1:8000")
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /cart/",
        "Disallow: /checkout/",
        "Disallow: /accounts/profile/",
        f"Sitemap: {site_url}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def custom_404_view(request, exception=None):
    return render(request, "404.html", status=404)
