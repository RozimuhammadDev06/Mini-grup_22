from django.urls import path
from api.v1.news.main import NewsListAPIView, PromotionListAPIView

app_name = 'news'

urlpatterns = [
    path('news/', NewsListAPIView.as_view(), name='news_list'),
    path('promotions/', PromotionListAPIView.as_view(), name='promotion_list'),
]