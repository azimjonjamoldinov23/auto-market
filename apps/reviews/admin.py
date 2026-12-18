from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "author_name", "rating", "is_approved", "is_verified", "is_demo", "created_at")
    list_filter = ("rating", "is_approved", "is_verified", "is_demo")
    list_editable = ("is_approved",)
    search_fields = ("author_name", "comment", "product__name")
