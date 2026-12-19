from django.db.models import Q
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import AllowAny
from news.models import News, Promotion
from api.v1.news.seriallazer import NewsSerializer, PromotionSerializer


class NewsListAPIView(generics.ListAPIView):
    serializer_class = NewsSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return News.objects.filter(
            is_published=True,
            published_at__lte=timezone.now(),
        ).order_by('-published_at')


class PromotionListAPIView(generics.ListAPIView):
    serializer_class = PromotionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        today = timezone.localdate()
        return Promotion.objects.filter(is_active=True).filter(
            Q(end_date__isnull=True) | Q(end_date__gte=today)
        ).order_by('-start_date', '-created_at')