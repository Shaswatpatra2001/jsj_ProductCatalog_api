from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema

from .models import Merchant
from .serializers import MerchantSerializer, MerchantCreateSerializer
from products.models import Product
from products.serializers import ProductListSerializer, ProductCreateSerializer

class MerchantViewSet(viewsets.ModelViewSet):
    queryset = Merchant.objects.filter(is_active=True).order_by('merchant_id')
    serializer_class = MerchantSerializer
    lookup_field = 'merchant_id'
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MerchantCreateSerializer
        return MerchantSerializer

    @swagger_auto_schema(
        operation_description="Retrieve all active merchants",
        responses={200: MerchantSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new merchant",
        request_body=MerchantCreateSerializer,
        responses={201: MerchantSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve merchant details",
        responses={200: MerchantSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update merchant details",
        request_body=MerchantCreateSerializer,
        responses={200: MerchantSerializer}
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partial update merchant details",
        request_body=MerchantCreateSerializer,
        responses={200: MerchantSerializer}
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a merchant",
        responses={204: 'No Content'}
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @swagger_auto_schema(
        method='get',
        operation_description="Get all products for a specific merchant",
        responses={200: ProductListSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], url_path='products')
    def merchant_products(self, request, merchant_id=None):
        """Get all products for a merchant"""
        merchant = self.get_object()
        products = Product.objects.filter(merchant=merchant, is_active=True)
        
        serializer = ProductListSerializer(products, many=True)
        return Response({
            'status': 'success',
            'data': serializer.data
        })

    @swagger_auto_schema(
        method='post',
        operation_description="Create a new product for a merchant",
        request_body=ProductCreateSerializer,
        responses={201: ProductListSerializer}
    )
    @action(detail=True, methods=['post'], url_path='products')
    def create_product(self, request, merchant_id=None):
        """Create a new product for a merchant"""
        merchant = self.get_object()
        serializer = ProductCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            product = serializer.save(merchant=merchant)
            return Response({
                'status': 'success',
                'message': 'Product created successfully',
                'data': ProductListSerializer(product).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'status': 'error',
            'message': 'Validation failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)