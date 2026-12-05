from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import DeliveryAddress

User = get_user_model()


class DeliveryAddressModuleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='Password123!')
        self.other = User.objects.create_user(username='user2', password='Password123!')
        self.list_create_url = reverse('address:list_create')

    def test_address_crud_and_default_switching(self):
        self.client.force_login(self.user)

        # Create first address -> automatically default
        resp1 = self.client.post(
            self.list_create_url,
            data={
                'title': 'Uy',
                'recipient_name': 'Abdurahmon',
                'phone': '+998901112233',
                'region': 'Toshkent',
                'district': 'Chilonzor',
                'street': 'Bunyodkor',
                'house': '10',
                'apartment': '5',
                'postal_code': '100000',
            },
            content_type='application/json',
        )
        self.assertEqual(resp1.status_code, 201)
        addr1_id = resp1.json()['id']
        self.assertTrue(resp1.json()['is_default'])

        # Create second address with is_default=True -> unsets first
        resp2 = self.client.post(
            self.list_create_url,
            data={
                'title': 'Ishxona',
                'phone': '+998909998877',
                'region': 'Toshkent',
                'district': 'Yunusobod',
                'street': 'Amir Temur',
                'house': '50',
                'is_default': True,
            },
            content_type='application/json',
        )
        self.assertEqual(resp2.status_code, 201)
        addr2_id = resp2.json()['id']
        self.assertFalse(DeliveryAddress.objects.get(pk=addr1_id).is_default)
        self.assertTrue(DeliveryAddress.objects.get(pk=addr2_id).is_default)

        # List addresses
        list_resp = self.client.get(self.list_create_url)
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(len(list_resp.json()['results']), 2)

        # Update addr1 via PATCH
        detail1_url = reverse('address:detail', args=[addr1_id])
        patch_resp = self.client.patch(
            detail1_url,
            data={'title': 'Yangi Uy'},
            content_type='application/json',
        )
        self.assertEqual(patch_resp.status_code, 200)
        self.assertEqual(patch_resp.json()['title'], 'Yangi Uy')

        # Set default back to addr1
        default_resp = self.client.post(reverse('address:set_default', args=[addr1_id]))
        self.assertEqual(default_resp.status_code, 200)
        self.assertTrue(DeliveryAddress.objects.get(pk=addr1_id).is_default)
        self.assertFalse(DeliveryAddress.objects.get(pk=addr2_id).is_default)

        # Delete addr1 -> addr2 promoted to default
        del_resp = self.client.delete(detail1_url)
        self.assertEqual(del_resp.status_code, 200)
        self.assertFalse(DeliveryAddress.objects.filter(pk=addr1_id).exists())
        self.assertTrue(DeliveryAddress.objects.get(pk=addr2_id).is_default)

    def test_cannot_access_other_users_address(self):
        other_addr = DeliveryAddress.objects.create(
            user=self.other,
            title='Begona',
            phone='+998901234567',
            region='Samarqand',
            district='Markaz',
            street='Registon',
            house='1',
        )
        self.client.force_login(self.user)
        detail_url = reverse('address:detail', args=[other_addr.pk])
        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(
            self.client.patch(detail_url, data={'title': 'Hack'}, content_type='application/json').status_code,
            404,
        )
        self.assertEqual(self.client.delete(detail_url).status_code, 404)
        self.assertEqual(self.client.post(reverse('address:set_default', args=[other_addr.pk])).status_code, 404)
