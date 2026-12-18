from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from apps.catalog.models import Product
from apps.orders.models import OrderItem
from .forms import ReviewForm


@require_POST
def add_review_view(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.product = product
        review.rating = int(form.cleaned_data["rating"])
        if request.user.is_authenticated:
            review.user = request.user
            review.is_verified = OrderItem.objects.filter(
                order__user=request.user, product=product
            ).exists()
        review.save()
        messages.success(request, "Sharhingiz uchun rahmat! U mahsulot sahifasiga qo'shildi.")
    else:
        messages.error(request, "Iltimos, sharh maydonlarini to'g'ri to'ldiring.")
    return redirect(f"{product.get_absolute_url()}#reviews")
