from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from address.models import DeliveryAddress
from order_status_history.models import OrderStatusHistory
from products.models import Product

from .models import Order, OrderItem, OrderStatusChoices

User = get_user_model()


class OrderHistoryModuleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer1', password='Password123!')
        self.other = User.objects.create_user(username='buyer2', password='Password123!')
        self.product = Product.objects.create(name='Gisht qizil', price='2500.00', stock=1000)
        self.address = DeliveryAddress.objects.create(
            user=self.user,
            title='Uy',
            phone='+998901234567',
            region='Toshkent',
            district='Chilonzor',
            street='Lutfiy',
            house='7',
        )
        self.order = Order.objects.create(
            user=self.user,
            delivery_address=self.address,
            total_price='250000.00',
            status=OrderStatusChoices.PENDING,
        )
        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            product_name=self.product.name,
            quantity=100,
            unit_price='2500.00',
        )
        self.other_order = Order.objects.create(
            user=self.other,
            total_price='50000.00',
            status=OrderStatusChoices.DELIVERED,
        )

    def test_order_list_only_shows_own_orders_and_filters_by_status(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse('orders:list'))
        self.assertEqual(resp.status_code, 200)
        results = resp.json()['results']
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['order_number'], self.order.order_number)

        filtered = self.client.get(reverse('orders:list'), {'status': OrderStatusChoices.DELIVERED})
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(len(filtered.json()['results']), 0)

        invalid = self.client.get(reverse('orders:list'), {'status': 'invalid_status'})
        self.assertEqual(invalid.status_code, 400)

    def test_order_detail_and_status_history_timeline(self):
        self.order.status = OrderStatusChoices.SHIPPED
        self.order.save()

        self.assertEqual(OrderStatusHistory.objects.filter(order=self.order).count(), 2)

        self.client.force_login(self.user)
        resp = self.client.get(reverse('orders:detail', args=[self.order.pk]))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['order_number'], self.order.order_number)
        self.assertEqual(len(data['items']), 1)
        self.assertEqual(data['items'][0]['product_name'], 'Gisht qizil')
        self.assertEqual(len(data['status_history']), 2)
        self.assertEqual(data['status_history'][-1]['status'], OrderStatusChoices.SHIPPED)

        history_resp = self.client.get(reverse('orders:status_history', args=[self.order.pk]))
        self.assertEqual(history_resp.status_code, 200)
        self.assertEqual(len(history_resp.json()['history']), 2)

    def test_cannot_view_other_users_order(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('orders:detail', args=[self.other_order.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('orders:status_history', args=[self.other_order.pk])).status_code, 404)
