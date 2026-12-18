from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("about/", views.about_view, name="about"),
    path("contact/", views.contact_view, name="contact"),
    path("faq/", views.faq_view, name="faq"),
    path("delivery/", views.delivery_view, name="delivery"),
    path("payment/", views.payment_view, name="payment"),
    path("privacy/", views.privacy_view, name="privacy"),
    path("terms/", views.terms_view, name="terms"),
    path("newsletter/subscribe/", views.newsletter_subscribe_view, name="newsletter_subscribe"),
    path("robots.txt", views.robots_txt_view, name="robots_txt"),
]
