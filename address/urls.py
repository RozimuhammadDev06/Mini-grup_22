from django.urls import path

from .views import address_detail_view, address_list_create_view, address_set_default_view

app_name = 'address'

urlpatterns = [
    path('', address_list_create_view, name='list_create'),
    path('<int:pk>/', address_detail_view, name='detail'),
    path('<int:pk>/set-default/', address_set_default_view, name='set_default'),
]
