from django.urls import path

from .views import (
    wishlist_clear_view,
    wishlist_detail_view,
    wishlist_list_create_view,
    wishlist_toggle_view,
)

app_name = 'wishlist'

urlpatterns = [
    path('', wishlist_list_create_view, name='list_create'),
    path('toggle/', wishlist_toggle_view, name='toggle_body'),
    path('toggle/<int:product_id>/', wishlist_toggle_view, name='toggle'),
    path('clear/', wishlist_clear_view, name='clear'),
    path('<int:pk>/', wishlist_detail_view, name='detail'),
]
