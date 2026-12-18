from apps.favorites.models import Favorite


def favorites_context(request):
    """Provide favorite product IDs set and count across all templates."""
    if request.user.is_authenticated:
        ids = set(
            Favorite.objects.filter(user=request.user).values_list("product_id", flat=True)
        )
        return {
            "favorite_product_ids": ids,
            "favorites_count": len(ids),
        }
    session_favs = set(int(x) for x in request.session.get("favorites", []) if str(x).isdigit())
    return {
        "favorite_product_ids": session_favs,
        "favorites_count": len(session_favs),
    }


def merge_session_favorites_to_user(request, user):
    session_favs = request.session.get("favorites", [])
    if not session_favs:
        return
    from apps.catalog.models import Product

    for pid in session_favs:
        try:
            product = Product.objects.get(pk=int(pid), is_active=True)
            Favorite.objects.get_or_create(user=user, product=product)
        except (ValueError, Product.DoesNotExist):
            continue
    request.session.pop("favorites", None)
