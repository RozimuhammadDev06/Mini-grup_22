from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from confing.api_utils import api_login_required, parse_request_data
from products.models import Product

from .models import WishlistItem


def _serialize_wishlist_item(request, item):
    product = item.product
    return {
        'id': item.id,
        'created_at': item.created_at.isoformat(),
        'product': {
            'id': product.id,
            'name': product.name,
            'slug': product.slug,
            'price': str(product.price),
            'discount_price': str(product.discount_price) if product.discount_price is not None else None,
            'effective_price': str(product.effective_price),
            'image': request.build_absolute_uri(product.image.url) if product.image else None,
            'stock': product.stock,
            'is_active': product.is_active,
        },
    }


@csrf_exempt
@require_http_methods(['GET', 'POST'])
@api_login_required
def wishlist_list_create_view(request):
    if request.method == 'GET':
        items = WishlistItem.objects.filter(user=request.user).select_related('product')
        return JsonResponse({'results': [_serialize_wishlist_item(request, item) for item in items]})

    data = parse_request_data(request)
    if data is None:
        return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)

    product_id = data.get('product_id') or data.get('product')
    if not product_id:
        return JsonResponse({'errors': {'product_id': ['Mahsulot ID kiritilishi shart.']}}, status=400)

    product = get_object_or_404(Product, pk=product_id, is_active=True)
    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    return JsonResponse(
        _serialize_wishlist_item(request, item),
        status=201 if created else 200,
    )


@csrf_exempt
@require_http_methods(['GET', 'DELETE'])
@api_login_required
def wishlist_detail_view(request, pk):
    item = get_object_or_404(
        WishlistItem.objects.select_related('product'),
        pk=pk,
        user=request.user,
    )
    if request.method == 'GET':
        return JsonResponse(_serialize_wishlist_item(request, item))

    item.delete()
    return JsonResponse({'message': "Mahsulot yoqtirilganlardan o'chirildi."}, status=200)


@csrf_exempt
@require_POST
@api_login_required
def wishlist_toggle_view(request, product_id=None):
    if product_id is None:
        data = parse_request_data(request)
        if data is None:
            return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)
        product_id = data.get('product_id') or data.get('product')

    if not product_id:
        return JsonResponse({'errors': {'product_id': ['Mahsulot ID kiritilishi shart.']}}, status=400)

    product = get_object_or_404(Product, pk=product_id, is_active=True)
    existing = WishlistItem.objects.filter(user=request.user, product=product).first()
    if existing:
        existing.delete()
        return JsonResponse({'added': False, 'product_id': product.id})

    item = WishlistItem.objects.create(user=request.user, product=product)
    return JsonResponse(
        {'added': True, 'item': _serialize_wishlist_item(request, item)},
        status=201,
    )


@csrf_exempt
@require_http_methods(['POST', 'DELETE'])
@api_login_required
def wishlist_clear_view(request):
    deleted_count, _ = WishlistItem.objects.filter(user=request.user).delete()
    return JsonResponse({'message': "Yoqtirilganlar ro'yxati tozalandi.", 'deleted_count': deleted_count})
