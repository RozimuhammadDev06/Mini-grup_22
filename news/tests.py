from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import News, Promotion


def results(resp):
    data = resp.json()
    return data['results'] if isinstance(data, dict) else data


class NewsListAPITests(APITestCase):
    def test_only_published_news_listed(self):
        News.objects.create(title='A', slug='a', content='x', is_published=True)
        News.objects.create(title='B', slug='b', content='x', is_published=False)
        resp = self.client.get(reverse('news:news_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual([n['title'] for n in results(resp)], ['A'])


class PromotionListAPITests(APITestCase):
    def setUp(self):
        today = timezone.localdate()
        Promotion.objects.create(title='Current', slug='cur', description='x',start_date=today - timedelta(days=1),end_date=today + timedelta(days=5))
        Promotion.objects.create(title='New', slug='new', description='x',start_date=today + timedelta(days=3))
        Promotion.objects.create(title='Expired', slug='exp', description='x',start_date=today - timedelta(days=10),end_date=today - timedelta(days=1))
        Promotion.objects.create(title='Inactive', slug='ina', description='x',start_date=today, is_active=False)

    def test_current_and_new_only(self):
        resp = self.client.get(reverse('news:promotion_list'))
        self.assertEqual(resp.status_code, 200)
        statuses = {p['title']: p['status'] for p in results(resp)}
        self.assertEqual(statuses, {'Current': 'current', 'New': 'new'})