from django.contrib import admin
from .models import DeliveryRegion, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "product_sku", "unit_price", "quantity", "line_total")


@admin.register(DeliveryRegion)
class DeliveryRegionAdmin(admin.ModelAdmin):
    list_display = ("name", "delivery_fee", "estimated_days", "sort_order", "is_active")
    list_editable = ("delivery_fee", "estimated_days", "sort_order", "is_active")
    search_fields = ("name",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "full_name",
        "phone",
        "total",
        "status",
        "created_at",
    )
    list_filter = ("status", "created_at")
    list_editable = ("status",)
    search_fields = ("order_number", "full_name", "phone", "address")
    list_per_page = 30
    date_hierarchy = "created_at"
    readonly_fields = ("order_number", "subtotal", "discount_amount", "delivery_fee", "total", "coupon_code", "created_at", "updated_at")
    inlines = [OrderItemInline]

    def lookup_allowed(self, lookup, value, request):
        if lookup == "archive":
            return True
        return super().lookup_allowed(lookup, value, request)

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        old_statuses = (Order.STATUS_DELIVERED, Order.STATUS_CANCELLED)
        if request.GET.get("archive") == "1":
            return queryset.filter(status__in=old_statuses)
        return queryset.exclude(status__in=old_statuses)

    fieldsets = (
        ("Buyurtma ma'lumotlari", {
            "fields": ("order_number", "user", "status", "payment_method")
        }),
        ("Mijoz va manzil", {
            "fields": ("full_name", "phone", "region", "region_name", "address", "comment")
        }),
        ("Moliyaviy hisob-kitob", {
            "fields": ("coupon", "coupon_code", "subtotal", "discount_amount", "delivery_fee", "total")
        }),
        ("Boshqaruv", {
            "fields": ("admin_note", "created_at", "updated_at")
        }),
    )
