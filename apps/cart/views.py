from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.catalog.models import Product
from apps.coupons.models import Coupon
from .models import CartItem
from .services import get_or_create_cart


def _serialize_cart(cart):
    items = list(cart.items.select_related("product"))
    return {
        "cart_count": sum(i.quantity for i in items),
        "subtotal": int(cart.subtotal),
        "coupon_discount": int(cart.coupon_discount),
        "product_savings": int(cart.product_savings),
        "total": int(cart.total),
        "coupon_code": cart.coupon.code if cart.coupon else "",
        "items": [
            {
                "id": i.id,
                "product_id": i.product_id,
                "name": i.product.name,
                "sku": i.product.sku,
                "url": i.product.get_absolute_url(),
                "image": i.product.image.url if i.product.image else "",
                "unit_price": int(i.unit_price),
                "quantity": i.quantity,
                "line_total": int(i.line_total),
                "max_stock": i.product.stock,
            }
            for i in items
        ],
    }


def _wants_json(request):
    return (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or "application/json" in request.headers.get("Accept", "")
    )


def cart_detail_view(request):
    cart = get_or_create_cart(request, create=True)
    items = list(cart.items.select_related("product", "product__category", "product__brand"))
    return render(
        request,
        "cart/cart.html",
        {
            "cart": cart,
            "items": items,
        },
    )


@require_POST
def cart_add_view(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if not product.in_stock:
        msg = "Kechirasiz, bu mahsulot hozirda omborda mavjud emas."
        if _wants_json(request):
            return JsonResponse({"ok": False, "message": msg}, status=400)
        messages.warning(request, msg)
        return redirect(request.META.get("HTTP_REFERER") or product.get_absolute_url())

    try:
        qty = max(1, int(request.POST.get("quantity", 1)))
    except ValueError:
        qty = 1

    cart = get_or_create_cart(request, create=True)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": 0})
    new_qty = min(item.quantity + qty, product.stock)
    item.quantity = new_qty
    item.save()

    msg = f"«{product.name}» savatchaga qo'shildi."
    if _wants_json(request):
        return JsonResponse({"ok": True, "message": msg, "cart": _serialize_cart(cart)})
    messages.success(request, msg)
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "cart:detail"
    return redirect(next_url)


@require_POST
def cart_update_view(request, item_id):
    cart = get_or_create_cart(request, create=True)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    action = request.POST.get("action", "")
    qty_raw = request.POST.get("quantity")

    if action == "inc":
        target = item.quantity + 1
    elif action == "dec":
        target = item.quantity - 1
    elif qty_raw is not None:
        try:
            target = int(qty_raw)
        except ValueError:
            target = item.quantity
    else:
        target = item.quantity

    if target <= 0:
        item.delete()
        msg = "Mahsulot savatchadan o'chirildi."
    else:
        max_stock = item.product.stock
        if max_stock > 0 and target > max_stock:
            target = max_stock
            msg = f"Omborda jami {max_stock} dona mavjud."
        else:
            msg = "Savatcha yangilandi."
        item.quantity = target
        item.save(update_fields=["quantity"])

    if _wants_json(request):
        return JsonResponse({"ok": True, "message": msg, "cart": _serialize_cart(cart)})
    messages.info(request, msg)
    return redirect("cart:detail")


@require_POST
def cart_remove_view(request, item_id):
    cart = get_or_create_cart(request, create=True)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    name = item.product.name
    item.delete()
    msg = f"«{name}» savatchadan olib tashlandi."
    if _wants_json(request):
        return JsonResponse({"ok": True, "message": msg, "cart": _serialize_cart(cart)})
    messages.info(request, msg)
    return redirect("cart:detail")


@require_POST
def cart_clear_view(request):
    cart = get_or_create_cart(request, create=False)
    if cart:
        cart.items.all().delete()
        cart.coupon = None
        cart.save(update_fields=["coupon"])
    msg = "Savatcha tozalandi."
    if _wants_json(request):
        return JsonResponse({"ok": True, "message": msg})
    messages.info(request, msg)
    return redirect("cart:detail")


@require_POST
def cart_apply_coupon_view(request):
    cart = get_or_create_cart(request, create=True)
    code = (request.POST.get("coupon_code") or "").strip().upper()
    if not code:
        messages.warning(request, "Kupon kodini kiriting.")
        return redirect("cart:detail")
    coupon = Coupon.objects.filter(code=code).first()
    if not coupon:
        messages.error(request, "Bunday kupon topilmadi.")
        return redirect("cart:detail")
    valid, msg = coupon.is_valid_for(cart.subtotal)
    if not valid:
        messages.warning(request, msg)
        return redirect("cart:detail")
    cart.coupon = coupon
    cart.save(update_fields=["coupon"])
    messages.success(request, msg)
    return redirect("cart:detail")


@require_POST
def cart_remove_coupon_view(request):
    cart = get_or_create_cart(request, create=False)
    if cart and cart.coupon:
        cart.coupon = None
        cart.save(update_fields=["coupon"])
        messages.info(request, "Kupon bekor qilindi.")
    return redirect("cart:detail")


def cart_summary_json(request):
    cart = get_or_create_cart(request, create=False)
    if not cart:
        return JsonResponse({"cart_count": 0, "subtotal": 0, "total": 0, "items": []})
    return JsonResponse(_serialize_cart(cart))
