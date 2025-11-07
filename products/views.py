from rest_framework import viewsets, status
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import os
from django.conf import settings

from .models import Product, Category, ProductImage
from .serializers import (
    ProductListSerializer, 
    ProductDetailSerializer,
    ProductCreateSerializer,
    CategorySerializer
)
from .filters import ProductFilter, PublicProductFilter

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = ProductListSerializer
    lookup_field = 'product_id'
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['product_name', 'description']
    ordering_fields = ['price', 'created_at', 'product_name']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).order_by('-created_at')
        
        # Filter by merchant if nested under merchant
        merchant_id = self.kwargs.get('merchant_pk')
        if merchant_id:
            queryset = queryset.filter(merchant__merchant_id=merchant_id)
            
        return queryset

    def get_serializer_class(self):
        if self.action == 'create':
            return ProductCreateSerializer
        elif self.action in ['retrieve', 'update', 'partial_update']:
            return ProductDetailSerializer
        return ProductListSerializer

    def perform_create(self, serializer):
        # If nested under merchant, automatically set the merchant
        merchant_id = self.kwargs.get('merchant_pk')
        if merchant_id:
            from merchants.models import Merchant
            try:
                merchant = Merchant.objects.get(merchant_id=merchant_id)
                serializer.save(merchant=merchant)
            except Merchant.DoesNotExist:
                from rest_framework import serializers
                raise serializers.ValidationError({"merchant": "Merchant not found"})
        else:
            serializer.save()

    @swagger_auto_schema(
        operation_description="List all products with filtering and search",
        responses={200: ProductListSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new product",
        request_body=ProductCreateSerializer,
        responses={201: ProductDetailSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Retrieve product details",
        responses={200: ProductDetailSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update product details",
        request_body=ProductCreateSerializer,
        responses={200: ProductDetailSerializer}
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partial update product details",
        request_body=ProductCreateSerializer,
        responses={200: ProductDetailSerializer}
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        method='post',
        operation_description="Upload product image",
        manual_parameters=[
            openapi.Parameter('image', openapi.IN_FORM, description="Image file", type=openapi.TYPE_FILE),
            openapi.Parameter('is_primary', openapi.IN_FORM, description="Set as primary image", type=openapi.TYPE_BOOLEAN)
        ],
        responses={
            201: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'status': openapi.Schema(type=openapi.TYPE_STRING),
                    'message': openapi.Schema(type=openapi.TYPE_STRING),
                    'data': openapi.Schema(type=openapi.TYPE_OBJECT)
                }
            ),
            404: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'status': openapi.Schema(type=openapi.TYPE_STRING),
                    'message': openapi.Schema(type=openapi.TYPE_STRING),
                    'detail': openapi.Schema(type=openapi.TYPE_STRING)
                }
            )
        }
    )
    @action(detail=True, methods=['post'], parser_classes=[MultiPartParser, FormParser], url_path='upload-image')
    def upload_image(self, request, product_id=None):
        """Upload product image"""
        try:
            product = self.get_object()
        except Product.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Product not found',
                'detail': f'Product with ID {product_id} does not exist'
            }, status=status.HTTP_404_NOT_FOUND)
        
        if 'image' not in request.FILES:
            return Response({
                'status': 'error',
                'message': 'No image file provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        image_file = request.FILES['image']
        
        # Validate file size with fallback if setting is missing
        max_image_size = getattr(settings, 'MAX_IMAGE_SIZE', 5 * 1024 * 1024)  # Default 5MB
        if image_file.size > max_image_size:
            return Response({
                'status': 'error',
                'message': f'Image size too large. Max {max_image_size//1024//1024}MB allowed'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate file type with fallback
        allowed_extensions = getattr(settings, 'ALLOWED_IMAGE_EXTENSIONS', ['.jpg', '.jpeg', '.png', '.webp'])
        file_extension = os.path.splitext(image_file.name)[1].lower()
        
        if file_extension not in allowed_extensions:
            return Response({
                'status': 'error',
                'message': f'Invalid image format. Allowed: {", ".join(allowed_extensions)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Additional content type validation with fallback
        valid_content_types = getattr(settings, 'ALLOWED_IMAGE_TYPES', ['image/jpeg', 'image/png', 'image/webp'])
        if image_file.content_type not in valid_content_types:
            return Response({
                'status': 'error',
                'message': f'Invalid image content type. Allowed: {", ".join(valid_content_types)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Create product image
            product_image = ProductImage.objects.create(
                product=product,
                image=image_file,
                is_primary=request.data.get('is_primary', 'false').lower() == 'true'
            )
            
            # If this is primary, unset others
            if product_image.is_primary:
                ProductImage.objects.filter(product=product).exclude(pk=product_image.pk).update(is_primary=False)
            
            return Response({
                'status': 'success',
                'message': 'Image uploaded successfully',
                'data': {
                    'image_id': product_image.id,
                    'image_url': product_image.image_url,
                    'is_primary': product_image.is_primary,
                    'product_id': product.product_id,
                    'product_name': product.product_name
                }
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'status': 'error',
                'message': f'Failed to upload image: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @swagger_auto_schema(
        method='patch',
        operation_description="Update product stock quantity",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'stock_quantity': openapi.Schema(type=openapi.TYPE_INTEGER),
                'operation': openapi.Schema(type=openapi.TYPE_STRING, enum=['set', 'increment', 'decrement'])
            }
        ),
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=True, methods=['patch'], url_path='update-stock')
    def update_stock(self, request, product_id=None):
        """Update product stock quantity"""
        product = self.get_object()
        
        stock_quantity = request.data.get('stock_quantity')
        operation = request.data.get('operation', 'set')  # 'set', 'increment', 'decrement'
        
        if stock_quantity is None:
            return Response({
                'status': 'error',
                'message': 'stock_quantity is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            stock_quantity = int(stock_quantity)
        except (TypeError, ValueError):
            return Response({
                'status': 'error',
                'message': 'stock_quantity must be a valid integer'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if operation == 'increment':
            product.stock_quantity += stock_quantity
        elif operation == 'decrement':
            product.stock_quantity = max(0, product.stock_quantity - stock_quantity)
        else:  # set operation
            product.stock_quantity = max(0, stock_quantity)
        
        product.in_stock = product.stock_quantity > 0
        product.save()
        
        return Response({
            'status': 'success',
            'message': 'Stock updated successfully',
            'data': {
                'product_id': product.product_id,
                'stock_quantity': product.stock_quantity,
                'in_stock': product.in_stock
            }
        })

    @swagger_auto_schema(
        method='get',
        operation_description="Get product images",
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=True, methods=['get'], url_path='images')
    def images(self, request, product_id=None):
        """Get all images for a product"""
        product = self.get_object()
        images = product.images.all()
        
        image_data = []
        for image in images:
            image_data.append({
                'image_id': image.id,
                'image_url': image.image_url,
                'is_primary': image.is_primary,
                'created_at': image.created_at
            })
        
        return Response({
            'status': 'success',
            'data': {
                'product_id': product.product_id,
                'images': image_data
            }
        })

    @swagger_auto_schema(
        method='delete',
        operation_description="Delete a product image",
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=True, methods=['delete'], url_path='images/(?P<image_id>[^/.]+)')
    def delete_image(self, request, product_id=None, image_id=None):
        """Delete a specific product image"""
        product = self.get_object()
        
        try:
            image = ProductImage.objects.get(id=image_id, product=product)
            image.delete()
            
            return Response({
                'status': 'success',
                'message': 'Image deleted successfully'
            })
        except ProductImage.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Image not found'
            }, status=status.HTTP_404_NOT_FOUND)

    @swagger_auto_schema(
        method='post',
        operation_description="Set image as primary",
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=True, methods=['post'], url_path='images/(?P<image_id>[^/.]+)/set-primary')
    def set_primary_image(self, request, product_id=None, image_id=None):
        """Set a specific image as primary"""
        product = self.get_object()
        
        try:
            # First, unset all primary images
            ProductImage.objects.filter(product=product).update(is_primary=False)
            
            # Set the specified image as primary
            image = ProductImage.objects.get(id=image_id, product=product)
            image.is_primary = True
            image.save()
            
            return Response({
                'status': 'success',
                'message': 'Primary image set successfully',
                'data': {
                    'image_id': image.id,
                    'image_url': image.image_url
                }
            })
        except ProductImage.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Image not found'
            }, status=status.HTTP_404_NOT_FOUND)

    @swagger_auto_schema(
        method='post',
        operation_description="Bulk update stock for multiple products",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'updates': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'product_id': openapi.Schema(type=openapi.TYPE_STRING),
                            'stock_quantity': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'operation': openapi.Schema(type=openapi.TYPE_STRING, enum=['set', 'increment', 'decrement'])
                        }
                    )
                )
            }
        ),
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=False, methods=['post'], url_path='bulk-update-stock')
    def bulk_update_stock(self, request):
        """Bulk update stock for multiple products"""
        updates_data = request.data.get('updates', [])
        
        if not isinstance(updates_data, list):
            return Response({
                'status': 'error',
                'message': 'Updates data must be a list'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        results = []
        errors = []
        
        for update_data in updates_data:
            product_id = update_data.get('product_id')
            stock_quantity = update_data.get('stock_quantity')
            operation = update_data.get('operation', 'set')
            
            if not product_id or stock_quantity is None:
                errors.append({
                    'product_id': product_id,
                    'error': 'Missing product_id or stock_quantity'
                })
                continue
            
            try:
                product = Product.objects.get(product_id=product_id, is_active=True)
                
                # Update stock based on operation
                if operation == 'increment':
                    product.stock_quantity += int(stock_quantity)
                elif operation == 'decrement':
                    product.stock_quantity = max(0, product.stock_quantity - int(stock_quantity))
                else:  # set operation
                    product.stock_quantity = max(0, int(stock_quantity))
                
                product.in_stock = product.stock_quantity > 0
                product.save()
                
                results.append({
                    'product_id': product.product_id,
                    'stock_quantity': product.stock_quantity,
                    'in_stock': product.in_stock
                })
                
            except Product.DoesNotExist:
                errors.append({
                    'product_id': product_id,
                    'error': 'Product not found'
                })
            except (TypeError, ValueError):
                errors.append({
                    'product_id': product_id,
                    'error': 'Invalid stock quantity'
                })
        
        return Response({
            'status': 'success',
            'message': f'Updated {len(results)} products, {len(errors)} failed',
            'data': {
                'updated': results,
                'errors': errors
            }
        })

    @swagger_auto_schema(
        method='get',
        operation_description="Check if a product exists",
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=False, methods=['get'], url_path='check-product/(?P<product_id>[^/.]+)')
    def check_product(self, request, product_id=None):
        """Check if a product exists"""
        try:
            product = Product.objects.get(product_id=product_id, is_active=True)
            return Response({
                'status': 'success',
                'exists': True,
                'data': {
                    'product_id': product.product_id,
                    'product_name': product.product_name,
                    'merchant': product.merchant.business_name
                }
            })
        except Product.DoesNotExist:
            return Response({
                'status': 'error',
                'exists': False,
                'message': f'Product with ID {product_id} not found'
            }, status=status.HTTP_404_NOT_FOUND)

class PublicProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.filter(is_active=True, in_stock=True).order_by('-created_at')
    serializer_class = ProductListSerializer
    lookup_field = 'product_id'
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = PublicProductFilter
    search_fields = ['product_name', 'description']
    ordering_fields = ['price', 'created_at']
    ordering = ['-created_at']

    @swagger_auto_schema(
        operation_description="Public endpoint to list all available products",
        responses={200: ProductListSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Public endpoint to view product details",
        responses={200: ProductDetailSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(is_active=True).order_by('name')
    serializer_class = CategorySerializer

    @swagger_auto_schema(
        operation_description="List all product categories",
        responses={200: CategorySerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get category details",
        responses={200: CategorySerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        method='get',
        operation_description="Get products in a specific category",
        responses={200: ProductListSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], url_path='products')
    def category_products(self, request, pk=None):
        """Get all products in a specific category"""
        category = self.get_object()
        products = Product.objects.filter(category=category, is_active=True, in_stock=True)
        
        # Apply filters
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        
        if min_price:
            products = products.filter(price__gte=min_price)
        if max_price:
            products = products.filter(price__lte=max_price)
        
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = ProductListSerializer(products, many=True)
        return Response({
            'status': 'success',
            'data': serializer.data
        })