from django.urls import path

from .views import change_password_view, profile_view

app_name = 'user_profiles'

urlpatterns = [
    path('', profile_view, name='profile'),
    path('change-password/', change_password_view, name='change_password'),
]
