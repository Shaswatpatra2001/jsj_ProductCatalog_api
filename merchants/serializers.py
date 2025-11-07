from rest_framework import serializers
from .models import Merchant

class MerchantSerializer(serializers.ModelSerializer):
    total_products = serializers.SerializerMethodField()
    
    class Meta:
        model = Merchant
        fields = [
            'merchant_id',
            'business_name', 
            'contact_email',
            'phone_number',
            'address',
            'is_active',
            'total_products',
            'created_at'
        ]
        read_only_fields = ['merchant_id', 'created_at']
    
    def get_total_products(self, obj):
        return obj.products.count()

class MerchantCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Merchant
        fields = [
            'merchant_id',
            'business_name',
            'contact_email', 
            'phone_number',
            'address'
        ]

class MerchantCatalogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Merchant
        fields = [
            'merchant_id',
            'business_name',
            'contact_email',
            'phone_number'
        ]