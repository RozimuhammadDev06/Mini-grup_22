from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .authentication import APIKeyAuthentication, HasAPIKey
from .filters import filter_products
from .models import Product
from api.v1.products.seriallazer import (
    ProductCreateSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ProductUpdateSerializer,
)


class APIKeyMixin:
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [HasAPIKey]


# ---------------------------------------------------------------- mahsulotlar
class ProductPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class ProductViewSet(APIKeyMixin,
                     viewsets.ModelViewSet):
    """
    GET  /api/v1/products/         — ro'yxat + filtrlar
    POST /api/v1/products/         — yangi mahsulot
    GET  /api/v1/products/<slug>/  — batafsil
    PUT/PATCH/DELETE /api/v1/products/<slug>/
    """
    lookup_field = 'slug'
    pagination_class = ProductPagination

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [HasAPIKey()]

    def get_serializer_class(self):
        if self.action == 'create':
            return ProductCreateSerializer
        if self.action in ('update', 'partial_update'):
            return ProductUpdateSerializer
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductListSerializer

    @staticmethod
    def _base_queryset():
        return Product.objects.all()

    def get_queryset(self):
        qs = self._base_queryset()
        # nofaol mahsulotni ham tahrirlash/o'chirish mumkin
        if self.action in ('update', 'partial_update', 'destroy'):
            return qs
        return qs.filter(is_active=True)

    def filter_queryset(self, queryset):
        if self.action != 'list':
            return queryset
        return filter_products(queryset, self.request.query_params)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        fresh = self._base_queryset().get(pk=product.pk)
        data = ProductDetailSerializer(
            fresh,
            context=self.get_serializer_context(),
        ).data
        return Response(data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            self.get_object(), data=request.data, partial=kwargs.get('partial', False))
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        fresh = self._base_queryset().get(pk=product.pk)
        return Response(ProductDetailSerializer(fresh, context=self.get_serializer_context()).data)


# ---------------------------------------------------------------- solishtirish
class CompareView(APIKeyMixin, APIView):
    """GET ?ids=1,2  yoki  POST {"ids":}  (2 tadan 4 tagacha)."""
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return self._compare(request, request.query_params.get('ids', '').split(','))

    def post(self, request):
        ids = request.data.get('ids') if isinstance(request.data, dict) else None
        if not isinstance(ids, list):
            raise ValidationError({'ids': "Ro'yxat bo'lishi kerak."})
        return self._compare(request, ids)

    def _compare(self, request, raw):
        try:
            ids = list(dict.fromkeys(int(i) for i in raw if str(i).strip()))
        except (TypeError, ValueError):
            raise ValidationError({'ids': "ID butun son bo'lishi kerak."})
        if not 2 <= len(ids) <= 4:
            raise ValidationError({'ids': "2 tadan 4 tagacha mahsulot tanlang."})
        found = {p.pk: p for p in Product.objects.filter(pk__in=ids, is_active=True)}
        if len(found) != len(ids):
            raise ValidationError({'ids': 'Mahsulot topilmadi.'})
        products = [found[i] for i in ids]

        rows = {}
        for product in products:
            for av in product.attribute_values.all():
                row = rows.setdefault(av.attribute.slug, {
                    'slug': av.attribute.slug, 'name': av.attribute.name,
                    'unit': av.attribute.unit, 'by_id': {}})
                row['by_id'][product.pk] = av.value
        attributes = []
        for row in rows.values():
            by_id = row.pop('by_id')
            row['values'] = [by_id.get(i) for i in ids]
            row['is_different'] = len(set(row['values'])) > 1
            attributes.append(row)

        data = ProductListSerializer(products, many=True, context={'request': request}).data
        return Response({'products': data, 'attributes': attributes})
