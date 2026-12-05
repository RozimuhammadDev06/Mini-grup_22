from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from confing.api_utils import api_login_required

from .models import Order, OrderStatusChoices


def _serialize_order_summary(order):
    return {
        'id': order.id,
        'order_number': order.order_number,
        'status': order.status,
        'status_display': order.get_status_display(),
        'payment_status': order.payment_status,
        'payment_status_display': order.get_payment_status_display(),
        'total_price': str(order.total_price),
        'items_count': getattr(order, 'items_count', order.items.count()),
        'created_at': order.created_at.isoformat(),
        'updated_at': order.updated_at.isoformat(),
    }


def _serialize_order_detail(order):
    data = _serialize_order_summary(order)
    data.update(
        {
            'delivery_address_id': order.delivery_address_id,
            'address_snapshot': order.address_snapshot,
            'notes': order.notes,
            'items': [
                {
                    'id': item.id,
                    'product_id': item.product_id,
                    'product_name': item.product_name,
                    'quantity': item.quantity,
                    'unit_price': str(item.unit_price),
                    'subtotal': str(item.subtotal),
                }
                for item in order.items.all()
            ],
            'status_history': [
                {
                    'id': h.id,
                    'status': h.status,
                    'status_display': h.get_status_display(),
                    'comment': h.comment,
                    'changed_by_id': h.changed_by_id,
                    'created_at': h.created_at.isoformat(),
                }
                for h in order.status_history.all()
            ],
        }
    )
    return data


@require_GET
@api_login_required
def order_list_view(request):
    status_filter = request.GET.get('status', '').strip()
    orders = Order.objects.filter(user=request.user).annotate(items_count=Count('items'))
    if status_filter:
        if status_filter not in OrderStatusChoices.values:
            return JsonResponse({'detail': "Noto'g'ri status filtri."}, status=400)
        orders = orders.filter(status=status_filter)

    return JsonResponse({'results': [_serialize_order_summary(o) for o in orders]})


@require_GET
@api_login_required
def order_detail_view(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related('items', 'status_history'),
        pk=pk,
        user=request.user,
    )
    return JsonResponse(_serialize_order_detail(order))


@require_GET
@api_login_required
def order_status_history_view(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related('status_history'),
        pk=pk,
        user=request.user,
    )
    history = [
        {
            'id': h.id,
            'status': h.status,
            'status_display': h.get_status_display(),
            'comment': h.comment,
            'changed_by_id': h.changed_by_id,
            'created_at': h.created_at.isoformat(),
        }
        for h in order.status_history.all()
    ]
    return JsonResponse({'order_number': order.order_number, 'status': order.status, 'history': history})
