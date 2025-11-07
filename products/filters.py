import django_filters
from django.db import models
from .models import Product

class ProductFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name='category__name', lookup_expr='iexact')
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    merchant_id = django_filters.CharFilter(field_name='merchant__merchant_id')
    in_stock = django_filters.BooleanFilter(field_name='in_stock')
    search = django_filters.CharFilter(method='filter_search')
    
    class Meta:
        model = Product
        fields = ['category', 'min_price', 'max_price', 'merchant_id', 'in_stock']
    
    def filter_search(self, queryset, name, value):
        return queryset.filter(
            models.Q(product_name__icontains=value) |
            models.Q(description__icontains=value)
        )

class PublicProductFilter(ProductFilter):
    class Meta:
        model = Product
        fields = ['category', 'min_price', 'max_price', 'merchant_id']