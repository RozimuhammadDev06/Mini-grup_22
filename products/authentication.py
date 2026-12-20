import hmac

from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import BasePermission


class APIKeyUser:
    """API kalit bilan kirgan klient uchun oddiy 'foydalanuvchi'."""
    is_authenticated = True
    is_anonymous = False


class APIKeyAuthentication(BaseAuthentication):
    """Header:  X-API-Key: <kalit>.  Kalitlar settings.API_KEYS ro'yxatida."""

    def authenticate(self, request):
        key = request.META.get('HTTP_X_API_KEY')
        if not key:
            return None
        valid_keys = getattr(settings, 'API_KEYS', [])
        if not any(hmac.compare_digest(key, k) for k in valid_keys):
            raise AuthenticationFailed("API kalit noto'g'ri.")
        return (APIKeyUser(), key)

    def authenticate_header(self, request):
        return 'X-API-Key'


class HasAPIKey(BasePermission):
    message = "X-API-Key header talab qilinadi."

    def has_permission(self, request, view):
        return bool(request.auth)