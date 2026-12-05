from django.contrib.auth import update_session_auth_hash
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from confing.api_utils import api_login_required, parse_request_data

from .forms import CustomPasswordChangeForm, UserInfoForm, UserProfileForm
from .models import UserProfile


def _serialize_profile(request, user, profile):
    return {
        'id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
        'avatar': request.build_absolute_uri(profile.avatar.url) if profile.avatar else None,
        'phone': profile.phone,
        'birth_date': profile.birth_date.isoformat() if profile.birth_date else None,
        'gender': profile.gender,
        'bio': profile.bio,
        'date_joined': user.date_joined.isoformat(),
        'updated_at': profile.updated_at.isoformat(),
    }


@csrf_exempt
@require_http_methods(['GET', 'PUT', 'PATCH', 'POST'])
@api_login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'GET':
        return JsonResponse(_serialize_profile(request, request.user, profile))

    data = parse_request_data(request)
    if data is None:
        return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)

    # For PATCH, preserve existing values for omitted fields
    if request.method == 'PATCH':
        defaults = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
            'phone': profile.phone,
            'birth_date': profile.birth_date.isoformat() if profile.birth_date else '',
            'gender': profile.gender,
            'bio': profile.bio,
        }
        for key, value in defaults.items():
            data.setdefault(key, value)

    user_form = UserInfoForm(data, instance=request.user)
    profile_form = UserProfileForm(data, request.FILES, instance=profile)

    if user_form.is_valid() and profile_form.is_valid():
        with transaction.atomic():
            user = user_form.save()
            profile = profile_form.save()
        return JsonResponse(
            {
                'message': "Shaxsiy ma'lumotlar muvaffaqiyatli yangilandi.",
                'profile': _serialize_profile(request, user, profile),
            }
        )

    errors = {}
    errors.update(user_form.errors)
    errors.update(profile_form.errors)
    return JsonResponse({'errors': errors}, status=400)


@csrf_exempt
@require_http_methods(['POST', 'PUT', 'PATCH'])
@api_login_required
def change_password_view(request):
    data = parse_request_data(request)
    if data is None:
        return JsonResponse({'detail': "Noto'g'ri JSON formati."}, status=400)

    # Support new_password / confirm_password aliases in addition to new_password1 / new_password2
    if 'new_password' in data and 'new_password1' not in data:
        data['new_password1'] = data.get('new_password')
        data['new_password2'] = data.get('confirm_password', data.get('new_password'))

    form = CustomPasswordChangeForm(user=request.user, data=data)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return JsonResponse({'message': "Parol muvaffaqiyatli o'zgartirildi."})

    return JsonResponse({'errors': form.errors}, status=400)
