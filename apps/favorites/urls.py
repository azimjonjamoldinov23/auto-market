from django.urls import path
from . import views

app_name = "favorites"

urlpatterns = [
    path("toggle/<int:product_id>/", views.toggle_favorite_view, name="toggle"),
]
