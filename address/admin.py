from django.contrib import admin

from .models import DeliveryAddress


@admin.register(DeliveryAddress)
class DeliveryAddressAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'region', 'district', 'phone', 'is_default', 'updated_at')
    search_fields = ('title', 'user__username', 'region', 'district', 'street', 'phone')
    list_filter = ('is_default', 'region')
