from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.checkout_view, name="checkout"),
    path("order/<str:order_number>/success/", views.order_success_view, name="success"),
    path("order/<str:order_number>/", views.order_detail_view, name="detail"),
]
