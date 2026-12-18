from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from apps.catalog.models import Product
from .models import Favorite


@require_POST
def toggle_favorite_view(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.user.is_authenticated:
        fav, created = Favorite.objects.get_or_create(user=request.user, product=product)
        if not created:
            fav.delete()
            added = False
            msg = f"«{product.name}» sevimlilardan olib tashlandi."
        else:
            added = True
            msg = f"«{product.name}» sevimlilarga qo'shildi."
        count = Favorite.objects.filter(user=request.user).count()
    else:
        favs = [int(x) for x in request.session.get("favorites", []) if str(x).isdigit()]
        if product.id in favs:
            favs.remove(product.id)
            added = False
            msg = f"«{product.name}» sevimlilardan olib tashlandi."
        else:
            favs.append(product.id)
            added = True
            msg = f"«{product.name}» sevimlilarga qo'shildi."
        request.session["favorites"] = favs
        request.session.modified = True
        count = len(favs)

    if is_ajax:
        return JsonResponse({"ok": True, "added": added, "count": count, "message": msg})
    messages.info(request, msg)
    return redirect(request.META.get("HTTP_REFERER") or product.get_absolute_url())
