from apps.cart.models import Cart


def get_or_create_cart(request, create=True):
    """Retrieve cart for authenticated user or guest session."""
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if not cart and create:
            cart = Cart.objects.create(user=request.user)
        return cart
    session_key = request.session.session_key
    if not session_key:
        if not create:
            return None
        request.session.create()
        session_key = request.session.session_key
    cart = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
    if not cart and create:
        cart = Cart.objects.create(session_key=session_key)
    return cart


def merge_session_cart_to_user(request, user, old_session_key=None):
    """Merge guest session cart items into user's database cart upon login."""
    skey = old_session_key or request.session.session_key
    if not skey:
        return
    guest_cart = Cart.objects.filter(session_key=skey, user__isnull=True).first()
    if not guest_cart:
        return
    user_cart, _ = Cart.objects.get_or_create(user=user)
    for item in guest_cart.items.select_related("product"):
        existing = user_cart.items.filter(product=item.product).first()
        max_qty = max(1, item.product.stock) if item.product.stock > 0 else item.quantity
        if existing:
            existing.quantity = min(existing.quantity + item.quantity, max_qty)
            existing.save(update_fields=["quantity"])
        else:
            item.cart = user_cart
            item.quantity = min(item.quantity, max_qty)
            item.save()
    if guest_cart.coupon and not user_cart.coupon:
        user_cart.coupon = guest_cart.coupon
        user_cart.save(update_fields=["coupon"])
    guest_cart.delete()
