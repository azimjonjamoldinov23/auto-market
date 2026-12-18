from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from apps.catalog.models import Category, Product


class StaticViewSitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return [
            "core:home",
            "catalog:product_list",
            "catalog:category_list",
            "core:about",
            "core:contact",
            "core:faq",
            "core:delivery",
            "core:payment",
            "core:privacy",
            "core:terms",
        ]

    def location(self, item):
        return reverse(item)


class CategorySitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Category.objects.filter(is_active=True)


class ProductSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.9

    def items(self):
        return Product.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at
