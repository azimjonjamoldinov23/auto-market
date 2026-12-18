from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, render

from apps.reviews.forms import ReviewForm
from .models import Brand, CarModel, Category, Product


def _apply_filters_and_sort(request, queryset):
    q = (request.GET.get("q") or "").strip()
    category_slug = (request.GET.get("category") or "").strip()
    brand_slug = (request.GET.get("brand") or "").strip()
    car_slug = (request.GET.get("car") or "").strip()
    min_price = (request.GET.get("min_price") or "").strip()
    max_price = (request.GET.get("max_price") or "").strip()
    in_stock = request.GET.get("in_stock") == "1"
    on_sale = request.GET.get("sale") == "1"
    sort = (request.GET.get("sort") or "popular").strip()

    if q:
        queryset = queryset.filter(
            Q(name__icontains=q)
            | Q(sku__icontains=q)
            | Q(brand__name__icontains=q)
            | Q(category__name__icontains=q)
            | Q(compatibility_text__icontains=q)
            | Q(short_description__icontains=q)
        )

    if category_slug:
        queryset = queryset.filter(category__slug=category_slug)

    if brand_slug:
        queryset = queryset.filter(brand__slug=brand_slug)

    if car_slug:
        queryset = queryset.filter(
            Q(compatible_models__slug=car_slug) | Q(compatibility_text__icontains=car_slug.replace("-", " "))
        ).distinct()

    if min_price.isdigit():
        queryset = queryset.filter(price__gte=int(min_price))
    if max_price.isdigit():
        queryset = queryset.filter(price__lte=int(max_price))

    if in_stock:
        queryset = queryset.filter(stock__gt=0, status=Product.STATUS_ACTIVE)

    if on_sale:
        queryset = queryset.filter(discount_price__isnull=False, discount_price__lt=F("price"))

    sort_map = {
        "price_asc": ("price", "id"),
        "price_desc": ("-price", "-id"),
        "new": ("-is_new", "-created_at"),
        "popular": ("-sold_count", "-is_featured", "-rating"),
        "rating": ("-rating", "-reviews_count", "-sold_count"),
    }
    order_fields = sort_map.get(sort, sort_map["popular"])
    queryset = queryset.order_by(*order_fields)

    return queryset, {
        "q": q,
        "selected_category": category_slug,
        "selected_brand": brand_slug,
        "selected_car": car_slug,
        "min_price": min_price,
        "max_price": max_price,
        "in_stock": in_stock,
        "on_sale": on_sale,
        "sort": sort,
    }


def product_list_view(request, category_slug=None):
    qs = Product.objects.filter(is_active=True).select_related("category", "brand")
    active_category = None
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug, is_active=True)
        qs = qs.filter(category=active_category)

    qs, filters = _apply_filters_and_sort(request, qs)
    if active_category and not filters["selected_category"]:
        filters["selected_category"] = active_category.slug

    page_size = getattr(settings, "CATALOG_PAGE_SIZE", 16)
    paginator = Paginator(qs, page_size)
    page_obj = paginator.get_page(request.GET.get("page"))

    categories = Category.objects.filter(is_active=True).annotate(
        active_count=Count("products", filter=Q(products__is_active=True))
    )
    brands = Brand.objects.filter(is_active=True).annotate(
        active_count=Count("products", filter=Q(products__is_active=True))
    ).filter(active_count__gt=0)
    car_models = CarModel.objects.all()

    return render(
        request,
        "catalog/list.html",
        {
            "page_obj": page_obj,
            "products": page_obj.object_list,
            "total_results": paginator.count,
            "active_category": active_category,
            "categories": categories,
            "brands": brands,
            "car_models": car_models,
            **filters,
        },
    )


def search_view(request):
    qs = Product.objects.filter(is_active=True).select_related("category", "brand")
    qs, filters = _apply_filters_and_sort(request, qs)

    page_size = getattr(settings, "CATALOG_PAGE_SIZE", 16)
    paginator = Paginator(qs, page_size)
    page_obj = paginator.get_page(request.GET.get("page"))

    categories = Category.objects.filter(is_active=True)
    brands = Brand.objects.filter(is_active=True)
    return render(
        request,
        "catalog/search.html",
        {
            "page_obj": page_obj,
            "products": page_obj.object_list,
            "total_results": paginator.count,
            "categories": categories,
            "brands": brands,
            **filters,
        },
    )


def category_list_view(request):
    categories = Category.objects.filter(is_active=True).annotate(
        active_count=Count("products", filter=Q(products__is_active=True))
    )
    return render(request, "catalog/categories.html", {"categories": categories})


def product_detail_view(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category", "brand").prefetch_related(
            "compatible_models", "gallery"
        ),
        slug=slug,
        is_active=True,
    )
    Product.objects.filter(pk=product.pk).update(views_count=F("views_count") + 1)

    reviews = product.reviews.filter(is_approved=True).order_by("-created_at")
    related_products = (
        Product.objects.filter(is_active=True, category=product.category)
        .exclude(pk=product.pk)
        .select_related("category", "brand")
        .order_by("-sold_count", "-rating")[:4]
    )
    review_form = ReviewForm(
        initial={"author_name": request.user.display_name if request.user.is_authenticated else ""}
    )
    return render(
        request,
        "catalog/detail.html",
        {
            "product": product,
            "reviews": reviews,
            "review_form": review_form,
            "related_products": related_products,
        },
    )
