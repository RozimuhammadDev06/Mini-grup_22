from django.test import override_settings
from rest_framework.test import APITestCase

from .models import Attribute, AttributeValue, Brand, Category, Product

KEY = {'HTTP_X_API_KEY': 'test-key'}


@override_settings(API_KEYS=['test-key'])
class ProductAPITests(APITestCase):
    base = '/api/v1/'

    def setUp(self):
        self.cat = Category.objects.create(name='Telefon', slug='telefon')
        self.brand = Brand.objects.create(name='Samsung', slug='samsung')
        self.ram = Attribute.objects.create(name='RAM', slug='ram', unit='GB')

    def post_product(self, **extra):
        body = {'name': 'Galaxy', 'price': '1000.00', 'category': 'telefon',
                'brand': 'samsung', 'attributes': [{'attribute': 'ram', 'value': '8'}]}
        body.update(extra)
        return self.client.post(self.base + 'products/', body, format='json', **KEY)

    def test_api_key_required(self):
        self.assertEqual(self.client.get(self.base + 'products/').status_code, 401)
        r = self.client.get(self.base + 'products/', HTTP_X_API_KEY='xato')
        self.assertEqual(r.status_code, 401)

    def test_create_and_detail(self):
        r = self.post_product(discount_price='900.00')
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data['final_price'], '900.00')
        self.assertEqual(r.data['attributes'][0]['value'], '8')
        d = self.client.get(self.base + f"products/{r.data['slug']}/", **KEY)
        self.assertEqual(d.status_code, 200)

    def test_discount_must_be_lower(self):
        self.assertEqual(self.post_product(discount_price='1000.00').status_code, 400)

    def test_filters(self):
        self.post_product()
        self.post_product(name='Pixel', price='2000.00', brand='samsung',
                          attributes=[{'attribute': 'ram', 'value': '12'}])
        g = lambda qs: self.client.get(self.base + 'products/' + qs, **KEY).data['count']
        self.assertEqual(g(''), 2)
        self.assertEqual(g('?min_price=1500'), 1)
        self.assertEqual(g('?attr_ram=8'), 1)
        self.assertEqual(g('?attr_ram=8,12'), 2)
        self.assertEqual(g('?category=telefon&brand=samsung'), 2)
        self.assertEqual(g('?category=yoq'), 0)
        meta = self.client.get(self.base + 'products/filters/', **KEY).data
        self.assertEqual(meta['brands'][0]['count'], 2)
        self.assertEqual(len(meta['attributes'][0]['values']), 2)

    def test_compare_get_and_post(self):
        a = self.post_product().data['id']
        b = self.post_product(name='Pixel',
                              attributes=[{'attribute': 'ram', 'value': '12'}]).data['id']
        r = self.client.get(self.base + f'compare/?ids={a},{b}', **KEY)
        self.assertEqual(r.status_code, 200, r.data)
        self.assertTrue(r.data['attributes'][0]['is_different'])
        r = self.client.post(self.base + 'compare/', {'ids': [a, b]}, format='json', **KEY)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get(self.base + f'compare/?ids={a}', **KEY).status_code, 400)

    def test_post_category_brand_attribute(self):
        r = self.client.post(self.base + 'categories/', {'name': 'Android', 'parent': 'telefon'},
                             format='json', **KEY)
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data['slug'], 'android')
        tree = self.client.get(self.base + 'categories/', **KEY).data
        self.assertEqual(tree[0]['children'][0]['slug'], 'android')
        self.assertEqual(self.client.post(self.base + 'brands/', {'name': 'Apple'},
                                          format='json', **KEY).status_code, 201)
        self.assertEqual(self.client.post(self.base + 'attributes/', {'name': 'Xotira', 'unit': 'GB'},
                                          format='json', **KEY).status_code, 201)

    def test_update_delete_and_parent_category(self):
        slug = self.post_product().data['slug']
        url = self.base + f'products/{slug}/'
        r = self.client.patch(url, {'stock': 5}, format='json', **KEY)
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(len(r.data['attributes']), 1)
        Category.objects.create(name='Elektronika', slug='elektronika')
        Category.objects.filter(slug='telefon').update(
            parent=Category.objects.get(slug='elektronika'))
        r = self.client.get(self.base + 'products/?category=elektronika', **KEY)
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(self.client.delete(url, **KEY).status_code, 204)
