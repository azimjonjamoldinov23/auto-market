from apps.catalog.models import Category
from apps.core.models import ContactInfo, SiteSettings


def site_context(request):
    """Global template context for site settings, contact info, and navbar categories."""
    site_settings = SiteSettings.get_solo()
    contact_info = ContactInfo.get_solo()
    nav_categories = Category.objects.filter(is_active=True).order_by("sort_order", "name")[:16]
    return {
        "site_settings": site_settings,
        "contact_info": contact_info,
        "nav_categories": nav_categories,
    }
