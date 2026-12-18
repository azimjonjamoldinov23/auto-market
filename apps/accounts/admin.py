from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "full_name_display", "email", "phone", "region", "is_staff", "date_joined")
    list_filter = ("is_staff", "is_superuser", "is_active", "is_demo")
    search_fields = ("username", "first_name", "last_name", "email", "phone")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Qo'shimcha ma'lumotlar", {"fields": ("phone", "region", "address", "is_demo")}),
    )

    @admin.display(description="F.I.Sh.")
    def full_name_display(self, obj):
        return obj.display_name
