from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from order_status_history.models import OrderStatusHistory

from .models import Order


@receiver(pre_save, sender=Order)
def track_previous_order_status(sender, instance, **kwargs):
    if instance.pk:
        previous = Order.objects.filter(pk=instance.pk).values_list('status', flat=True).first()
        instance._previous_status = previous
    else:
        instance._previous_status = None


@receiver(post_save, sender=Order)
def record_order_status_history(sender, instance, created, **kwargs):
    if created:
        OrderStatusHistory.objects.create(
            order=instance,
            status=instance.status,
            comment='Buyurtma yaratildi',
        )
    elif getattr(instance, '_previous_status', None) != instance.status:
        OrderStatusHistory.objects.create(
            order=instance,
            status=instance.status,
            comment=f"Holat yangilandi: {instance.get_status_display()}",
        )
