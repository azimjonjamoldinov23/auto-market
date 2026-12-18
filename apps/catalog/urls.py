from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("catalog/", views.product_list_view, name="product_list"),
    path("categories/", views.category_list_view, name="category_list"),
    path("category/<slug:category_slug>/", views.product_list_view, name="category_detail"),
    path("product/<slug:slug>/", views.product_detail_view, name="product_detail"),
    path("search/", views.search_view, name="search"),
]
