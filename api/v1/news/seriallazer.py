from django.utils import timezone
from rest_framework import serializers
from news.models import News, Promotion


class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = (
            'id', 'title', 'slug', 'short_description',
            'content', 'image', 'published_at',
        )

class PromotionSerializer(serializers.ModelSerializer):
    status = serializers.SerializerMethodField()

    class Meta:
        model = Promotion
        fields = (
            'id', 'title', 'slug', 'description', 'image',
            'start_date', 'end_date', 'status',
        )

    def get_status(self, obj):
        today = timezone.localdate()
        if obj.start_date > today:
            return 'new'
        if obj.end_date is not None and obj.end_date < today:
            return 'expired'
        return 'current'