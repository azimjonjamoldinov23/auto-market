from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ("product", "quantity", "added_at")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session_key", "coupon", "items_count", "updated_at")
    search_fields = ("user__username", "session_key")
    inlines = [CartItemInline]

    @admin.display(description="Elementlar soni")
    def items_count(self, obj):
        return obj.total_items
