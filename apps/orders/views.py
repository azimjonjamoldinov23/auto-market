from decimal import Decimal
from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render

from apps.cart.services import get_or_create_cart
from apps.catalog.models import Product
from apps.core.models import SiteSettings
from apps.coupons.models import Coupon
from .forms import CheckoutForm
from .models import DeliveryRegion, Order, OrderItem


def checkout_view(request):
    cart = get_or_create_cart(request, create=False)
    if not cart or not cart.items.exists():
        messages.warning(request, "Buyurtma berish uchun avval savatchaga mahsulot qo'shing.")
        return redirect("catalog:product_list")

    items = list(cart.items.select_related("product"))
    regions = list(DeliveryRegion.objects.filter(is_active=True))
    site_settings = SiteSettings.get_solo()
    free_threshold = site_settings.free_delivery_threshold or Decimal("1000000")

    initial = {}
    if request.user.is_authenticated:
        initial["full_name"] = request.user.display_name
        initial["phone"] = request.user.phone
        initial["address"] = request.user.address
        if request.user.region:
            match = next((r for r in regions if r.name.lower() == request.user.region.lower()), None)
            if match:
                initial["region"] = match
    if regions and "region" not in initial:
        initial["region"] = regions[0]

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Lock products and recalculate everything strictly on backend
                    subtotal = Decimal("0")
                    prepared_items = []
                    for ci in cart.items.select_related("product"):
                        prod = Product.objects.select_for_update().get(pk=ci.product_id)
                        if not prod.is_active:
                            raise ValueError(f"«{prod.name}» hozirda sotuvda emas.")
                        if prod.stock < ci.quantity:
                            raise ValueError(
                                f"«{prod.name}» omborda yetarli emas (mavjud: {prod.stock} dona)."
                            )
                        unit_price = prod.final_price
                        line_total = unit_price * ci.quantity
                        subtotal += line_total
                        prepared_items.append((prod, ci.quantity, unit_price, line_total))

                    if not prepared_items:
                        raise ValueError("Savatcha bo'sh.")

                    # Coupon re-validation
                    discount_amount = Decimal("0")
                    applied_coupon = None
                    coupon_code = ""
                    if cart.coupon_id:
                        coupon = Coupon.objects.select_for_update().filter(pk=cart.coupon_id).first()
                        if coupon:
                            valid, _ = coupon.is_valid_for(subtotal)
                            if valid:
                                discount_amount = coupon.calculate_discount(subtotal)
                                applied_coupon = coupon
                                coupon_code = coupon.code
                                coupon.used_count = F("used_count") + 1
                                coupon.save(update_fields=["used_count"])

                    region = form.cleaned_data["region"]
                    delivery_fee = (
                        Decimal("0")
                        if (subtotal - discount_amount) >= free_threshold
                        else region.delivery_fee
                    )
                    total = max(subtotal - discount_amount + delivery_fee, Decimal("0"))

                    order = form.save(commit=False)
                    order.user = request.user if request.user.is_authenticated else None
                    order.region_name = region.name
                    order.coupon = applied_coupon
                    order.coupon_code = coupon_code
                    order.subtotal = subtotal
                    order.discount_amount = discount_amount
                    order.delivery_fee = delivery_fee
                    order.total = total
                    order.save()

                    for prod, qty, unit_price, line_total in prepared_items:
                        OrderItem.objects.create(
                            order=order,
                            product=prod,
                            product_name=prod.name,
                            product_sku=prod.sku,
                            unit_price=unit_price,
                            quantity=qty,
                            line_total=line_total,
                        )
                        prod.stock -= qty
                        prod.sold_count += qty
                        if prod.stock == 0:
                            prod.status = Product.STATUS_OUT
                        prod.save(update_fields=["stock", "sold_count", "status"])

                    # Clear cart
                    cart.items.all().delete()
                    cart.coupon = None
                    cart.save(update_fields=["coupon"])

                    # Save last order number in session so guest can view confirmation page
                    recent = list(request.session.get("recent_orders", []))
                    recent.append(order.order_number)
                    request.session["recent_orders"] = recent[-10:]

                messages.success(
                    request, f"Buyurtmangiz qabul qilindi! Buyurtma raqami: {order.order_number}"
                )
                return redirect("orders:success", order_number=order.order_number)
            except ValueError as exc:
                messages.error(request, str(exc))
    else:
        form = CheckoutForm(initial=initial)

    region_fees = {str(r.id): int(r.delivery_fee) for r in regions}
    return render(
        request,
        "orders/checkout.html",
        {
            "form": form,
            "cart": cart,
            "items": items,
            "regions": regions,
            "region_fees": region_fees,
            "free_threshold": int(free_threshold),
        },
    )


def _can_view_order(request, order: Order) -> bool:
    if request.user.is_staff:
        return True
    if request.user.is_authenticated and order.user_id == request.user.id:
        return True
    if order.order_number in request.session.get("recent_orders", []):
        return True
    return False


def order_success_view(request, order_number):
    order = get_object_or_404(Order.objects.prefetch_related("items"), order_number=order_number)
    if not _can_view_order(request, order):
        messages.warning(request, "Bu buyurtmani ko'rish uchun tizimga kiring.")
        return redirect("accounts:login")
    return render(request, "orders/success.html", {"order": order})


def order_detail_view(request, order_number):
    order = get_object_or_404(Order.objects.prefetch_related("items", "items__product"), order_number=order_number)
    if not _can_view_order(request, order):
        messages.warning(request, "Bu buyurtmani ko'rish uchun ruxsat yo'q.")
        return redirect("accounts:login")
    return render(request, "orders/detail.html", {"order": order})
