from rest_framework import serializers
from .models import Product, Category
from merchants.serializers import MerchantCatalogSerializer

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'parent', 'is_active']

class ProductListSerializer(serializers.ModelSerializer):
    merchant = MerchantCatalogSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'product_id',
            'product_name',
            'price',
            'image_url',
            'merchant',
            'category_name',
            'in_stock',
            'created_at'
        ]

class ProductDetailSerializer(serializers.ModelSerializer):
    merchant = MerchantCatalogSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'product_id',
            'product_name',
            'description',
            'price',
            'image_url',
            'merchant',
            'category',
            'in_stock',
            'stock_quantity',
            'created_at',
            'updated_at'
        ]

class ProductCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'product_id',
            'product_name',
            'description',
            'category',
            'price',
            'image_url',
            'stock_quantity'
        ]
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value
    
    def validate_stock_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError("Stock quantity cannot be negative.")
        return value