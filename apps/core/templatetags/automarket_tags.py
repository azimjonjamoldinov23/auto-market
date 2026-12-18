from django import template

register = template.Library()


@register.filter(name="uzs")
def format_uzs(value):
    """Format number as Uzbek Som with thin space thousands separator."""
    try:
        num = int(round(float(value)))
    except (TypeError, ValueError):
        return "0 so'm"
    return f"{num:,}".replace(",", " ") + " so'm"


@register.filter(name="num_space")
def num_space(value):
    """Format number with space thousands separator."""
    try:
        num = int(round(float(value)))
    except (TypeError, ValueError):
        return "0"
    return f"{num:,}".replace(",", " ")


@register.filter(name="get_item")
def get_item(dictionary, key):
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return ""


@register.filter(name="range_stars")
def range_stars(value):
    try:
        rating = int(round(float(value)))
    except (TypeError, ValueError):
        rating = 0
    return range(max(0, min(5, rating)))


@register.simple_tag(takes_context=True)
def url_replace(context, **kwargs):
    """Preserve current GET parameters while replacing/removing specific keys."""
    request = context.get("request")
    if not request:
        return ""
    query = request.GET.copy()
    for key, value in kwargs.items():
        if value is None or value == "":
            query.pop(key, None)
        else:
            query[key] = str(value)
    return query.urlencode()
