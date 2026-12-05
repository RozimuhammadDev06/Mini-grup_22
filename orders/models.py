import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class OrderStatusChoices(models.TextChoices):
    PENDING = 'pending', 'Kutilmoqda'
    CONFIRMED = 'confirmed', 'Tasdiqlandi'
    PROCESSING = 'processing', 'Tayyorlanmoqda'
    SHIPPED = 'shipped', "Yo'lda"
    DELIVERED = 'delivered', 'Yetkazib berildi'
    CANCELLED = 'cancelled', 'Bekor qilindi'


class PaymentStatusChoices(models.TextChoices):
    UNPAID = 'unpaid', "To'lanmagan"
    PAID = 'paid', "To'langan"
    REFUNDED = 'refunded', 'Qaytarilgan'


class Order(models.Model):
    StatusChoices = OrderStatusChoices
    PaymentStatusChoices = PaymentStatusChoices

    order_number = models.CharField(max_length=32, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
    )
    delivery_address = models.ForeignKey(
        'address.DeliveryAddress',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
    )
    address_snapshot = models.TextField(blank=True, default='')
    status = models.CharField(
        max_length=20,
        choices=OrderStatusChoices.choices,
        default=OrderStatusChoices.PENDING,
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatusChoices.choices,
        default=PaymentStatusChoices.UNPAID,
    )
    total_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Buyurtma'
        verbose_name_plural = 'Buyurtmalar'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.order_number:
            date_part = timezone.localdate().strftime('%Y%m%d')
            self.order_number = f"ORD-{date_part}-{uuid.uuid4().hex[:6].upper()}"
        if not self.address_snapshot and self.delivery_address:
            self.address_snapshot = self.delivery_address.full_address()
        super().save(*args, **kwargs)

    @property
    def status_badge_class(self):
        return {
            OrderStatusChoices.PENDING: 'badge-warning',
            OrderStatusChoices.CONFIRMED: 'badge-info',
            OrderStatusChoices.PROCESSING: 'badge-primary',
            OrderStatusChoices.SHIPPED: 'badge-info',
            OrderStatusChoices.DELIVERED: 'badge-success',
            OrderStatusChoices.CANCELLED: 'badge-danger',
        }.get(self.status, 'badge-secondary')

    def __str__(self):
        return f"{self.order_number} ({self.user.username})"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='order_items',
    )
    product_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = 'Buyurtma mahsuloti'
        verbose_name_plural = 'Buyurtma mahsulotlari'

    def save(self, *args, **kwargs):
        if not self.product_name and self.product:
            self.product_name = self.product.name
        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
