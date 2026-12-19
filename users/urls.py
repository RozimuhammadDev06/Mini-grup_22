from django.urls import path
from .views import login_view, logout_view, register_view
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from . import jwt_views
from .views import login_view, logout_view, register_view
app_name = 'users'

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
     path('jwt/register/', jwt_views.RegisterView.as_view(), name='jwt_register'),
    path('jwt/login/', jwt_views.LoginView.as_view(), name='jwt_login'),
    path('jwt/logout/', jwt_views.LogoutView.as_view(), name='jwt_logout'),
    path('jwt/refresh/', TokenRefreshView.as_view(), name='jwt_refresh'),
    path('jwt/forgot-password/', jwt_views.ForgotPasswordView.as_view(), name='jwt_forgot'),
    path('jwt/reset-password/', jwt_views.ResetPasswordView.as_view(), name='jwt_reset'),
]
