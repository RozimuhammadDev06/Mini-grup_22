from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from products.models import Product

from .models import WishlistItem

User = get_user_model()


class WishlistModuleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='wish_user', password='Password123!')
        self.other = User.objects.create_user(username='wish_other', password='Password123!')
        self.product1 = Product.objects.create(name='Sement M500', price='85000.00', stock=20)
        self.product2 = Product.objects.create(name='Armatura 12mm', price='120000.00', stock=50)
        self.list_create_url = reverse('wishlist:list_create')

    def test_wishlist_crud_and_toggle(self):
        self.client.force_login(self.user)

        # Create
        resp = self.client.post(
            self.list_create_url,
            data={'product_id': self.product1.pk},
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 201)
        item_id = resp.json()['id']

        # Duplicate add returns 200 without creating a second item
        dup_resp = self.client.post(
            self.list_create_url,
            data={'product_id': self.product1.pk},
            content_type='application/json',
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertEqual(WishlistItem.objects.filter(user=self.user).count(), 1)

        # List
        list_resp = self.client.get(self.list_create_url)
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(len(list_resp.json()['results']), 1)

        # Toggle adds product2, then removes product2
        toggle_url = reverse('wishlist:toggle', args=[self.product2.pk])
        t1 = self.client.post(toggle_url)
        self.assertEqual(t1.status_code, 201)
        self.assertTrue(t1.json()['added'])

        t2 = self.client.post(toggle_url)
        self.assertEqual(t2.status_code, 200)
        self.assertFalse(t2.json()['added'])

        # Delete item
        del_resp = self.client.delete(reverse('wishlist:detail', args=[item_id]))
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(WishlistItem.objects.filter(user=self.user).count(), 0)

        # Clear all
        WishlistItem.objects.create(user=self.user, product=self.product1)
        WishlistItem.objects.create(user=self.user, product=self.product2)
        clear_resp = self.client.delete(reverse('wishlist:clear'))
        self.assertEqual(clear_resp.status_code, 200)
        self.assertEqual(clear_resp.json()['deleted_count'], 2)

    def test_cannot_access_other_users_wishlist_item(self):
        other_item = WishlistItem.objects.create(user=self.other, product=self.product1)
        self.client.force_login(self.user)
        detail_url = reverse('wishlist:detail', args=[other_item.pk])
        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(self.client.delete(detail_url).status_code, 404)
        self.assertTrue(WishlistItem.objects.filter(pk=other_item.pk).exists())
