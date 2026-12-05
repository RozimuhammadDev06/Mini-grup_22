from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from confing.api_utils import api_login_required, parse_request_data

from .forms import DeliveryAddressForm
from .models import DeliveryAddress


def _serialize_address(address):
    return {
        'id': address.id,
        'title': address.title,
        'recipient_name': address.recipient_name,
        'phone': address.phone,
        'region': address.region,
        'district': address.district,
        'street': address.street,
        'house': address.house,
        'apartment': address.apartment,
        'postal_code': address.postal_code,
        'comment': address.comment,
        'is_default': address.is_default,
        'full_address': address.full_address(),
        'created_at': address.created_at.isoformat(),
        'updated_at': address.updated_at.isoformat(),
    }


@csrf_exempt
@require_http_methods(['GET', 'POST'])
@api_login_required
def address_list_create_view(request):
    if request.method == 'GET':
        addresses = DeliveryAddress.objects.filter(user=request.user)
        return JsonResponse({'results': [_serialize_address(a) for a in addresses]})

    data = parse_request_data(request)
    if data is None:
        return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)

    form = DeliveryAddressForm(data)
    if form.is_valid():
        address = form.save(commit=False)
        address.user = request.user
        address.save()
        return JsonResponse(_serialize_address(address), status=201)

    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(['GET', 'PUT', 'PATCH', 'DELETE'])
@api_login_required
def address_detail_view(request, pk):
    address = get_object_or_404(DeliveryAddress, pk=pk, user=request.user)

    if request.method == 'GET':
        return JsonResponse(_serialize_address(address))

    if request.method == 'DELETE':
        was_default = address.is_default
        address.delete()
        if was_default:
            next_addr = DeliveryAddress.objects.filter(user=request.user).first()
            if next_addr:
                next_addr.is_default = True
                next_addr.save()
        return JsonResponse({'message': "Manzil o'chirildi."}, status=200)

    data = parse_request_data(request)
    if data is None:
        return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)

    if request.method == 'PATCH':
        defaults = {
            'title': address.title,
            'recipient_name': address.recipient_name,
            'phone': address.phone,
            'region': address.region,
            'district': address.district,
            'street': address.street,
            'house': address.house,
            'apartment': address.apartment,
            'postal_code': address.postal_code,
            'comment': address.comment,
            'is_default': address.is_default,
        }
        for key, value in defaults.items():
            data.setdefault(key, value)

    form = DeliveryAddressForm(data, instance=address)
    if form.is_valid():
        updated = form.save()
        return JsonResponse(_serialize_address(updated))

    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_POST
@api_login_required
def address_set_default_view(request, pk):
    address = get_object_or_404(DeliveryAddress, pk=pk, user=request.user)
    address.is_default = True
    address.save()
    return JsonResponse(_serialize_address(address))
