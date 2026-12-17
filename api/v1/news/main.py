from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from news.models import News, Promotion
from api.v1.news.seriallazer import NewsSerializer, PromotionSerializer

class NewsListAPIView(generics.ListCreateAPIView):
    serializer_class = NewsSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return News.objects.published()

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'natija': "Yangi o'zgarish qo'shildi", 'data': serializer.data},
            status=status.HTTP_201_CREATED
        )


class PromotionListAPIView(generics.ListCreateAPIView):
    serializer_class = PromotionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Promotion.objects.current_and_new()

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'natija': "Yangi o'zgarish qo'shildi", 'data': serializer.data},
            status=status.HTTP_201_CREATED
        )
