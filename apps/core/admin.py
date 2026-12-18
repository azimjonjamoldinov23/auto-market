from django.contrib import admin
from .models import (
    Banner,
    ContactInfo,
    ContactMessage,
    FAQ,
    NewsletterSubscriber,
    SiteSettings,
)

# Admin panel branding
admin.site.site_header = "AUTO MARKET — Boshqaruv paneli"
admin.site.site_title = "AUTO MARKET Admin"
admin.site.index_title = "Biznes boshqaruv tizimi"
admin.site.index_template = "admin/index.html"


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ("site_name", "tagline", "free_delivery_threshold", "updated_at")

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    list_display = ("phone", "telegram", "instagram", "email", "updated_at")

    def has_add_permission(self, request):
        return not ContactInfo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ("title", "position", "sort_order", "is_active", "created_at")
    list_filter = ("position", "is_active")
    list_editable = ("sort_order", "is_active")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("question", "answer")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "subject", "is_read", "created_at")
    list_filter = ("is_read", "created_at")
    list_editable = ("is_read",)
    search_fields = ("full_name", "phone", "email", "message")
    readonly_fields = ("full_name", "phone", "email", "subject", "message", "created_at")


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "is_active", "created_at")
    list_filter = ("is_active",)
    list_editable = ("is_active",)
    search_fields = ("email",)
