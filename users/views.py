from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from confing.api_utils import api_login_required, parse_request_data

from .forms import UserRegisterForm


def _user_payload(user):
    return {
        'id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
    }


@csrf_exempt
@require_POST
def register_view(request):
    data = parse_request_data(request)
    if data is None:
        return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)

    # Support both password/password_confirm and password1/password2
    if 'password' in data and 'password1' not in data:
        data['password1'] = data.get('password')
        data['password2'] = data.get('password_confirm', data.get('password'))

    form = UserRegisterForm(data)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return JsonResponse(
            {
                'message': "Ro'yxatdan o'tish muvaffaqiyatli yakunlandi.",
                'user': _user_payload(user),
            },
            status=201,
        )
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_POST
def login_view(request):
    data = parse_request_data(request)
    if data is None:
        return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)

    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({'detail': "Foydalanuvchi nomi yoki parol noto'g'ri."}, status=400)

    login(request, user)
    return JsonResponse({'message': 'Tizimga muvaffaqiyatli kirdingiz.', 'user': _user_payload(user)})


@csrf_exempt
@require_POST
@api_login_required
def logout_view(request):
    logout(request)
    return JsonResponse({'message': 'Tizimdan chiqdingiz.'})
