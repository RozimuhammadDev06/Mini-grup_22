from rest_framework import generics
from rest_framework.permissions import AllowAny

from news.models import News, Promotion

from .seriallazer import NewsSerializer, PromotionSerializer


class NewsListAPIView(generics.ListAPIView):
    """Sayt yangiliklari roʻyxati."""

    serializer_class = NewsSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return News.objects.published()


class PromotionListAPIView(generics.ListAPIView):
    """Amaldagi va yangi aksiyalar roʻyxati."""

    serializer_class = PromotionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Promotion.objects.current_and_new()