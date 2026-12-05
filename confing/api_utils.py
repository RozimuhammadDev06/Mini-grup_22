import json
from functools import wraps

from django.http import JsonResponse


def api_login_required(view_func):
    """Return 401 JSON when an unauthenticated client calls a protected endpoint."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {'detail': 'Authentication credentials were not provided.'},
                status=401,
            )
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
