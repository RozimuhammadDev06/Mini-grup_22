from django.urls import path

from .views import order_detail_view, order_list_view, order_status_history_view

app_name = 'orders'

urlpatterns = [
    path('', order_list_view, name='list'),
    path('<int:pk>/', order_detail_view, name='detail'),
    path('<int:pk>/status-history/', order_status_history_view, name='status_history'),
]
