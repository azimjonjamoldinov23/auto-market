from apps.cart.services import get_or_create_cart


def cart_context(request):
    """Global cart badge & drawer preview context."""
    cart = get_or_create_cart(request, create=False)
    if not cart:
        return {
            "global_cart": None,
            "cart_count": 0,
            "cart_preview_items": [],
            "cart_subtotal": 0,
        }
    items = list(cart.items.select_related("product", "product__category")[:20])
    total_count = sum(i.quantity for i in items)
    subtotal = sum(i.line_total for i in items)
    return {
        "global_cart": cart,
        "cart_count": total_count,
        "cart_preview_items": items[:6],
        "cart_subtotal": subtotal,
    }
