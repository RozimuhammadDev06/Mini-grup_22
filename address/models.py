from django.conf import settings
from django.db import models, transaction


class DeliveryAddress(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='addresses',
    )
    title = models.CharField(max_length=100, help_text='Masalan: Uy, Ishxona')
    recipient_name = models.CharField(max_length=150, blank=True, default='')
    phone = models.CharField(max_length=20)
    region = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    street = models.CharField(max_length=255)
    house = models.CharField(max_length=50)
    apartment = models.CharField(max_length=50, blank=True, default='')
    postal_code = models.CharField(max_length=20, blank=True, default='')
    comment = models.TextField(blank=True, default='')
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Yetkazib berish manzili'
        verbose_name_plural = 'Yetkazib berish manzillari'
        ordering = ['-is_default', '-updated_at']

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if not self.pk and not DeliveryAddress.objects.filter(user=self.user).exists():
                self.is_default = True
            if self.is_default:
                DeliveryAddress.objects.filter(user=self.user, is_default=True).exclude(
                    pk=self.pk
                ).update(is_default=False)
            super().save(*args, **kwargs)

    def full_address(self):
        parts = [self.region, self.district, self.street, f"{self.house}-uy"]
        if self.apartment:
            parts.append(f"{self.apartment}-xonadon")
        if self.postal_code:
            parts.append(f"({self.postal_code})")
        return ', '.join(parts)

    def __str__(self):
        return f"{self.title} — {self.region}, {self.street}, {self.house}"
