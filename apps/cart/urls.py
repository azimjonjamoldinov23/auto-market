from django.urls import path
from . import views

app_name = "cart"

urlpatterns = [
    path("", views.cart_detail_view, name="detail"),
    path("summary/", views.cart_summary_json, name="summary"),
    path("add/<int:product_id>/", views.cart_add_view, name="add"),
    path("update/<int:item_id>/", views.cart_update_view, name="update"),
    path("remove/<int:item_id>/", views.cart_remove_view, name="remove"),
    path("clear/", views.cart_clear_view, name="clear"),
    path("coupon/apply/", views.cart_apply_coupon_view, name="apply_coupon"),
    path("coupon/remove/", views.cart_remove_coupon_view, name="remove_coupon"),
]
