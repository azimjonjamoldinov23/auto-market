from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse

from apps.cart.services import merge_session_cart_to_user
from apps.catalog.models import Product
from apps.favorites.context_processors import merge_session_favorites_to_user
from apps.favorites.models import Favorite
from apps.orders.models import Order

from .forms import LoginForm, ProfileForm, RegisterForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    old_session_key = request.session.session_key
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            merge_session_cart_to_user(request, user, old_session_key=old_session_key)
            merge_session_favorites_to_user(request, user)
            messages.success(request, "Ro'yxatdan muvaffaqiyatli o'tdingiz! Xush kelibsiz.")
            return redirect("accounts:profile")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    old_session_key = request.session.session_key
    next_url = request.GET.get("next") or request.POST.get("next") or reverse("accounts:profile")
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            merge_session_cart_to_user(request, user, old_session_key=old_session_key)
            merge_session_favorites_to_user(request, user)
            messages.success(request, f"Xush kelibsiz, {user.display_name}!")
            if next_url.startswith("/"):
                return redirect(next_url)
            return redirect("accounts:profile")
        messages.error(request, "Login yoki parol noto'g'ri.")
    else:
        form = LoginForm(request)
    return render(request, "accounts/login.html", {"form": form, "next": next_url})


def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.info(request, "Siz hisobingizdan chiqdingiz.")
        return redirect("core:home")
    return redirect("accounts:profile")


@login_required
def profile_view(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil ma'lumotlaringiz saqlandi.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)

    orders_count = Order.objects.filter(user=request.user).count()
    favorites_count = Favorite.objects.filter(user=request.user).count()
    recent_orders = Order.objects.filter(user=request.user)[:5]
    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "orders_count": orders_count,
            "favorites_count": favorites_count,
            "recent_orders": recent_orders,
        },
    )


@login_required
def my_orders_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "accounts/orders.html", {"orders": orders})


def favorites_view(request):
    if request.user.is_authenticated:
        favs = Favorite.objects.filter(user=request.user).select_related(
            "product", "product__category", "product__brand"
        )
        products = [f.product for f in favs if f.product.is_active]
    else:
        ids = [int(x) for x in request.session.get("favorites", []) if str(x).isdigit()]
        products = list(
            Product.objects.filter(id__in=ids, is_active=True).select_related("category", "brand")
        )
    return render(request, "accounts/favorites.html", {"products": products})
