import json
from functools import wraps

from django.http import JsonResponse
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import TokenError

_jwt_auth = JWTAuthentication()


def _authenticate_jwt(request):
    header = request.META.get('HTTP_AUTHORIZATION', '')
    if not header.startswith('Bearer '):
        return None
    try:
        result = _jwt_auth.authenticate(request)
    except (AuthenticationFailed, TokenError):
        return None
    return result[0] if result else None


def api_login_required(view_func):
    """Session yoki JWT bilan kirmagan mijozga 401 JSON qaytaradi."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            user = _authenticate_jwt(request)
            if user is None:
                return JsonResponse(
                    {'detail': 'Authentication credentials were not provided.'},
                    status=401,
                )
            request.user = user
        return view_func(request, *args, **kwargs)

    return wrapper


def parse_request_data(request):
    """Parse JSON request body or fall back to form data for multipart/form-data."""
    content_type = request.content_type or ''
    if 'application/json' in content_type:
        if not request.body:
            return {}
        try:
            data = json.loads(request.body.decode('utf-8'))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None
    return request.POST.dict()