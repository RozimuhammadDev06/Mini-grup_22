from django.conf import settings
from django.db import models

from orders.models import OrderStatusChoices


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='status_history',
    )
    status = models.CharField(
        max_length=20,
        choices=OrderStatusChoices.choices,
    )
    comment = models.TextField(blank=True, default='')
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='order_status_changes',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Buyurtma holati tarixi'
        verbose_name_plural = 'Buyurtma holatlari tarixi'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.order.order_number}: {self.get_status_display()}"
