from django.contrib import admin, messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import path
from django.utils.html import format_html

from .excel_io import export_products_xlsx, import_products_from_file
from .models import Brand, CarModel, Category, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ("image", "alt_text", "sort_order")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("thumb", "name", "slug", "products_count", "sort_order", "is_active", "is_featured", "is_demo")
    list_editable = ("sort_order", "is_active", "is_featured")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Rasm")
    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width:44px;height:36px;object-fit:cover;border-radius:6px;border:1px solid #29313D;">', obj.image.url)
        return "—"

    @admin.display(description="Mahsulotlar")
    def products_count(self, obj):
        return obj.products.count()


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "products_count", "is_featured", "is_active", "is_demo")
    list_editable = ("is_featured", "is_active")
    search_fields = ("name", "country")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Mahsulotlar")
    def products_count(self, obj):
        return obj.products.count()


@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ("make", "model_name", "year_range")
    list_filter = ("make",)
    search_fields = ("make", "model_name")
    prepopulated_fields = {"slug": ("make", "model_name")}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    change_list_template = "admin/catalog_product_changelist.html"
    list_display = (
        "thumb",
        "name",
        "sku",
        "category",
        "price",
        "stock",
        "status",
        "is_active",
    )
    list_filter = ("category", "brand", "status", "is_active")
    list_editable = ("stock", "is_active")
    search_fields = ("name", "sku", "compatibility_text", "brand__name", "category__name")
    prepopulated_fields = {"slug": ("name", "sku")}
    filter_horizontal = ("compatible_models",)
    inlines = [ProductImageInline]
    actions = ["export_selected_xlsx", "mark_active", "mark_inactive"]
    list_per_page = 30
    ordering = ("name",)

    def lookup_allowed(self, lookup, value, request):
        if lookup == "inventory":
            return True
        return super().lookup_allowed(lookup, value, request)

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        if request.GET.get("inventory") == "1":
            extra_context["title"] = "Omborxona"
            extra_context["is_inventory"] = True
        return super().changelist_view(request, extra_context=extra_context)

    fieldsets = (
        ("Asosiy ma'lumotlar", {
            "fields": ("name", "slug", "sku", "category", "brand", "image")
        }),
        ("Narx va ombor", {
            "fields": ("price", "discount_price", "stock", "status")
        }),
        ("Tavsif va avtomobilga mosligi", {
            "classes": ("collapse",),
            "fields": ("short_description", "description", "specifications", "compatibility_text", "compatible_models")
        }),
        ("Qo'shimcha belgilar va statistika", {
            "classes": ("collapse",),
            "fields": ("is_active", "is_featured", "is_new", "is_bestseller", "is_demo", "rating", "reviews_count", "sold_count")
        }),
    )

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path("export-xlsx/", self.admin_site.admin_view(self.export_all_view), name="catalog_product_export_xlsx"),
            path("import-xlsx/", self.admin_site.admin_view(self.import_view), name="catalog_product_import_xlsx"),
        ]
        return custom + urls

    @admin.display(description="Rasm")
    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width:46px;height:38px;object-fit:cover;border-radius:6px;border:1px solid #29313D;">', obj.image.url)
        return "—"

    @admin.action(description="Tanlangan mahsulotlarni Excel (.xlsx) ga eksport qilish")
    def export_selected_xlsx(self, request, queryset):
        data = export_products_xlsx(queryset)
        response = HttpResponse(
            data,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="auto_market_products.xlsx"'
        return response

    @admin.action(description="Faollashtirish")
    def mark_active(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Nofaol qilish")
    def mark_inactive(self, request, queryset):
        queryset.update(is_active=False)

    def export_all_view(self, request):
        data = export_products_xlsx(Product.objects.all())
        response = HttpResponse(
            data,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="auto_market_all_products.xlsx"'
        return response

    def import_view(self, request):
        if request.method == "POST" and request.FILES.get("excel_file"):
            created, updated, errors = import_products_from_file(request.FILES["excel_file"])
            if created or updated:
                messages.success(
                    request,
                    f"Import yakunlandi: {created} ta yangi mahsulot qo'shildi, {updated} ta yangilandi.",
                )
            for err in errors[:10]:
                messages.warning(request, err)
            return redirect("admin:catalog_product_changelist")
        context = {
            **self.admin_site.each_context(request),
            "title": "Excel / CSV orqali mahsulot import qilish",
        }
        return render(request, "admin/catalog_import.html", context)
