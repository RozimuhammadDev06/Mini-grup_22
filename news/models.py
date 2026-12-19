from django.db import models
from django.utils import timezone


class NewsQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True, published_at__lte=timezone.now())


class News(models.Model):
    title = models.CharField('Sarlavha', max_length=255)
    slug = models.SlugField('Slug', max_length=255, unique=True)
    short_description = models.CharField('Qisqa tavsif', max_length=500, blank=True)
    content = models.TextField('Matn')
    image = models.ImageField('Rasm', upload_to='news/', blank=True, null=True)
    is_published = models.BooleanField('Chop etilgan', default=True)
    published_at = models.DateTimeField('Chop etilgan vaqt', default=timezone.now)
    created_at = models.DateTimeField('Yaratilgan', auto_now_add=True)
    updated_at = models.DateTimeField('Yangilangan', auto_now=True)

    objects = NewsQuerySet.as_manager()

    class Meta:
        verbose_name = 'Yangilik'
        verbose_name_plural = 'Yangiliklar'
        ordering = ['-published_at']

    def __str__(self):
        return self.title


class PromotionQuerySet(models.QuerySet):
    def current(self):
        today = timezone.localdate()
        return (
            self.filter(is_active=True, start_date__lte=today)
            .filter(models.Q(end_date__isnull=True) | models.Q(end_date__gte=today))
        )

    def upcoming(self):
        return self.filter(is_active=True, start_date__gt=timezone.localdate())

    def current_and_new(self):
        today = timezone.localdate()
        return self.filter(is_active=True).filter(
            models.Q(end_date__isnull=True) | models.Q(end_date__gte=today)
        )


class Promotion(models.Model):
    title = models.CharField('Sarlavha', max_length=255)
    slug = models.SlugField('Slug', max_length=255, unique=True)
    description = models.TextField('Tavsif')
    image = models.ImageField('Rasm', upload_to='promotions/', blank=True, null=True)
    start_date = models.DateField('Boshlanish sanasi', default=timezone.localdate)
    end_date = models.DateField('Tugash sanasi', blank=True, null=True)
    is_active = models.BooleanField('Faol', default=True)
    created_at = models.DateTimeField('Yaratilgan', auto_now_add=True)
    updated_at = models.DateTimeField('Yangilangan', auto_now=True)

    objects = PromotionQuerySet.as_manager()

    class Meta:
        verbose_name = 'Aksiya'
        verbose_name_plural = 'Aksiyalar'
        ordering = ['-start_date', '-created_at']

    def __str__(self):
        return self.title

    @property
    def is_current(self):
        today = timezone.localdate()
        return (
            self.is_active
            and self.start_date <= today
            and (self.end_date is None or self.end_date >= today)
        )

    @property
    def is_upcoming(self):
        return self.is_active and self.start_date > timezone.localdate()