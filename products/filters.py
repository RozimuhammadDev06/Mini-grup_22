from decimal import Decimal, InvalidOperation

from rest_framework.exceptions import ValidationError

from .models import Product

ORDERING = {
    'price': 'final_price',
    '-price': '-final_price',
    'newest': '-created_at',
    'name': 'name',
}


def _decimal(params, key):
    raw = params.get(key)
    if raw in (None, ''):
        return None
    try:
        value = Decimal(raw)
    except InvalidOperation:
        value = None
    if value is None or not value.is_finite():
        raise ValidationError({key: "Son bo'lishi kerak."})
    return value


def filter_products(qs, params):
    """
    ?category=slug                 (podkategoriyalar bilan birga)
    ?brand=slug1,slug2
    ?min_price=100&max_price=500   (chegirma narxi hisobga olinadi)
    ?in_stock=1
    ?q=qidiruv
    ?attr_<slug>=v1,v2             (bir parametr ichida OR, parametrlar orasida AND)
    ?ordering=price|-price|newest|name
    """
    category = params.get('category')
    if category:
        cat = Category.objects.filter(slug=category, is_active=True).first()
        qs = qs.filter(category_id__in=cat.get_descendant_ids()) if cat else qs.none()

    brands = [b for b in params.get('brand', '').split(',') if b]
    if brands:
        qs = qs.filter(brand__slug__in=brands)

    min_price, max_price = _decimal(params, 'min_price'), _decimal(params, 'max_price')
    if min_price is not None:
        qs = qs.filter(final_price__gte=min_price)
    if max_price is not None:
        qs = qs.filter(final_price__lte=max_price)

    if params.get('in_stock') in ('1', 'true', 'True'):
        qs = qs.filter(stock__gt=0)

    q = params.get('q', '').strip()
    if q:
        qs = qs.filter(name__icontains=q)

    for key in params.keys():
        if key.startswith('attr_'):
            values = [v for v in params.get(key, '').split(',') if v]
            if values:
                matching = Product.objects.filter(
                    attribute_values__attribute__slug=key[5:],
                    attribute_values__value__in=values,
                ).values('pk')
                qs = qs.filter(pk__in=matching)

    return qs.order_by(ORDERING.get(params.get('ordering'), '-created_at'))