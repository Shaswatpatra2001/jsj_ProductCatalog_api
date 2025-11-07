# merchants/views.py

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.db.models import Q
from decimal import Decimal

from .models import Merchant
from .serializers import MerchantSerializer, MerchantCreateSerializer
from products.models import Product
from products.serializers import ProductListSerializer, ProductCreateSerializer, ProductDetailSerializer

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
        method='get',
        operation_description="Get all products for a specific merchant",
        manual_parameters=[
            openapi.Parameter('merchant_id', openapi.IN_QUERY, description="Merchant ID", type=openapi.TYPE_STRING, required=True),
            openapi.Parameter('category', openapi.IN_QUERY, description="Filter by category", type=openapi.TYPE_STRING),
            openapi.Parameter('in_stock', openapi.IN_QUERY, description="Filter by stock status", type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('min_price', openapi.IN_QUERY, description="Minimum price", type=openapi.TYPE_NUMBER),
            openapi.Parameter('max_price', openapi.IN_QUERY, description="Maximum price", type=openapi.TYPE_NUMBER),
        ],
        responses={200: ProductListSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], url_path='merchant-products')
    def merchant_products(self, request):
        """Get all products for a merchant with filtering"""
        merchant_id = request.query_params.get('merchant_id')
        
        if not merchant_id:
            return Response({
                'status': 'error',
                'message': 'merchant_id parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            merchant = Merchant.objects.get(merchant_id=merchant_id, is_active=True)
        except Merchant.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Merchant not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        products = Product.objects.filter(merchant=merchant, is_active=True)
        
        # Apply filters
        category = request.query_params.get('category')
        in_stock = request.query_params.get('in_stock')
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        
        if category:
            products = products.filter(category__name__iexact=category)
        if in_stock is not None:
            products = products.filter(in_stock=in_stock.lower() == 'true')
        if min_price:
            try:
                products = products.filter(price__gte=float(min_price))
            except (TypeError, ValueError):
                return Response({
                    'status': 'error',
                    'message': 'Invalid min_price value'
                }, status=status.HTTP_400_BAD_REQUEST)
        if max_price:
            try:
                products = products.filter(price__lte=float(max_price))
            except (TypeError, ValueError):
                return Response({
                    'status': 'error',
                    'message': 'Invalid max_price value'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = ProductListSerializer(products, many=True)
        return Response({
            'status': 'success',
            'data': {
                'merchant': {
                    'merchant_id': merchant.merchant_id,
                    'business_name': merchant.business_name
                },
                'products': serializer.data,
                'total_products': products.count()
            }
        })

    @swagger_auto_schema(
        method='post',
        operation_description="Create a new product for a merchant",
        request_body=ProductCreateSerializer,
        responses={201: ProductDetailSerializer}
    )
    @action(detail=True, methods=['post'], url_path='create-product')
    def create_product(self, request, merchant_id=None):
        """Create a new product for a merchant"""
        merchant = self.get_object()
        serializer = ProductCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            product = serializer.save(merchant=merchant)
            return Response({
                'status': 'success',
                'message': 'Product created successfully',
                'data': ProductDetailSerializer(product).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'status': 'error',
            'message': 'Validation failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        method='get',
        operation_description="Get products with low stock for a merchant",
        manual_parameters=[
            openapi.Parameter('threshold', openapi.IN_QUERY, description="Low stock threshold", type=openapi.TYPE_INTEGER, default=10)
        ],
        responses={200: ProductListSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], url_path='low-stock-products')
    def low_stock_products(self, request, merchant_id=None):
        """Get products with low stock for a merchant"""
        merchant = self.get_object()
        threshold = int(request.query_params.get('threshold', 10))
        
        low_stock_products = Product.objects.filter(
            merchant=merchant,
            is_active=True,
            stock_quantity__lte=threshold,
            stock_quantity__gt=0
        ).order_by('stock_quantity')
        
        serializer = ProductListSerializer(low_stock_products, many=True)
        
        return Response({
            'status': 'success',
            'data': {
                'threshold': threshold,
                'count': low_stock_products.count(),
                'products': serializer.data
            }
        })

    @swagger_auto_schema(
        method='get',
        operation_description="Get out-of-stock products for a merchant",
        responses={200: ProductListSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], url_path='out-of-stock-products')
    def out_of_stock_products(self, request, merchant_id=None):
        """Get out-of-stock products for a merchant"""
        merchant = self.get_object()
        
        out_of_stock_products = Product.objects.filter(
            merchant=merchant,
            is_active=True,
            stock_quantity=0
        )
        
        serializer = ProductListSerializer(out_of_stock_products, many=True)
        
        return Response({
            'status': 'success',
            'data': {
                'count': out_of_stock_products.count(),
                'products': serializer.data
            }
        })

    @swagger_auto_schema(
        method='get',
        operation_description="Get zero stock products for a merchant",
        responses={200: ProductListSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], url_path='zero-stock-products')
    def zero_stock_products(self, request, merchant_id=None):
        """Get products with zero stock for a merchant"""
        merchant = self.get_object()
        
        zero_stock_products = Product.objects.filter(
            merchant=merchant,
            is_active=True,
            stock_quantity=0,
            in_stock=False
        )
        
        serializer = ProductListSerializer(zero_stock_products, many=True)
        
        return Response({
            'status': 'success',
            'data': {
                'count': zero_stock_products.count(),
                'products': serializer.data
            }
        })

    @swagger_auto_schema(
        method='post',
        operation_description="Bulk create products for a merchant",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'products': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_OBJECT)
                )
            }
        ),
        responses={201: ProductListSerializer(many=True)}
    )
    @action(detail=True, methods=['post'], url_path='products/bulk-create')
    def bulk_create_products(self, request, merchant_id=None):
        """Bulk create products for a merchant"""
        merchant = self.get_object()
        products_data = request.data.get('products', [])
        
        if not isinstance(products_data, list):
            return Response({
                'status': 'error',
                'message': 'Products data must be a list'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        created_products = []
        errors = []
        
        for index, product_data in enumerate(products_data):
            serializer = ProductCreateSerializer(data=product_data)
            if serializer.is_valid():
                product = serializer.save(merchant=merchant)
                created_products.append(ProductListSerializer(product).data)
            else:
                errors.append({
                    'index': index,
                    'errors': serializer.errors
                })
        
        return Response({
            'status': 'success',
            'message': f'Created {len(created_products)} products, {len(errors)} failed',
            'data': {
                'created': created_products,
                'errors': errors
            }
        }, status=status.HTTP_207_MULTI_STATUS if errors else status.HTTP_201_CREATED)

    @swagger_auto_schema(
        method='patch',
        operation_description="Bulk update products for a merchant",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'updates': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_OBJECT)
                )
            }
        ),
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=True, methods=['patch'], url_path='products/bulk-update')
    def bulk_update_products(self, request, merchant_id=None):
        """Bulk update products for a merchant"""
        merchant = self.get_object()
        updates_data = request.data.get('updates', [])
        
        if not isinstance(updates_data, list):
            return Response({
                'status': 'error',
                'message': 'Updates data must be a list'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        updated_count = 0
        errors = []
        
        for update_data in updates_data:
            product_id = update_data.get('product_id')
            if not product_id:
                errors.append({'product_id': 'Missing product_id'})
                continue
            
            try:
                product = Product.objects.get(product_id=product_id, merchant=merchant)
                serializer = ProductCreateSerializer(product, data=update_data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    updated_count += 1
                else:
                    errors.append({
                        'product_id': product_id,
                        'errors': serializer.errors
                    })
            except Product.DoesNotExist:
                errors.append({
                    'product_id': product_id,
                    'errors': 'Product not found or does not belong to merchant'
                })
        
        return Response({
            'status': 'success',
            'message': f'Updated {updated_count} products, {len(errors)} failed',
            'data': {
                'updated_count': updated_count,
                'errors': errors
            }
        })

    @swagger_auto_schema(
        method='patch',
        operation_description="Bulk update stock for merchant products",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'stock_updates': openapi.Schema(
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
    @action(detail=True, methods=['patch'], url_path='products/bulk-update-stock')
    def bulk_update_stock(self, request, merchant_id=None):
        """Bulk update stock for merchant products"""
        merchant = self.get_object()
        stock_updates = request.data.get('stock_updates', [])
        
        if not isinstance(stock_updates, list):
            return Response({
                'status': 'error',
                'message': 'Stock updates data must be a list'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        updated_count = 0
        errors = []
        
        for update_data in stock_updates:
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
                product = Product.objects.get(product_id=product_id, merchant=merchant)
                
                # Update stock based on operation
                if operation == 'increment':
                    product.stock_quantity += int(stock_quantity)
                elif operation == 'decrement':
                    product.stock_quantity = max(0, product.stock_quantity - int(stock_quantity))
                else:  # set operation
                    product.stock_quantity = max(0, int(stock_quantity))
                
                product.in_stock = product.stock_quantity > 0
                product.save()
                updated_count += 1
                
            except Product.DoesNotExist:
                errors.append({
                    'product_id': product_id,
                    'error': 'Product not found or does not belong to merchant'
                })
            except (TypeError, ValueError):
                errors.append({
                    'product_id': product_id,
                    'error': 'Invalid stock quantity'
                })
        
        return Response({
            'status': 'success',
            'message': f'Updated stock for {updated_count} products, {len(errors)} failed',
            'data': {
                'updated_count': updated_count,
                'errors': errors
            }
        })

    @swagger_auto_schema(
        method='get',
        operation_description="Get catalog analytics for a merchant",
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=True, methods=['get'], url_path='catalog-stats')
    def catalog_stats(self, request, merchant_id=None):
        """Get catalog analytics for a merchant"""
        merchant = self.get_object()
        
        # Get all products for this merchant
        products = Product.objects.filter(merchant=merchant, is_active=True)
        
        # Basic counts
        total_products = products.count()
        in_stock_products = products.filter(in_stock=True).count()
        out_of_stock_products = products.filter(in_stock=False).count()
        
        # Calculate all statistics in Python to avoid complex DB annotations
        category_stats = {}
        total_inventory_value = Decimal('0.00')
        min_price = None
        max_price = None
        total_price = Decimal('0.00')
        
        for product in products:
            # Category statistics
            category_name = product.category.name if product.category else 'Uncategorized'
            if category_name not in category_stats:
                category_stats[category_name] = {
                    'product_count': 0,
                    'total_price': Decimal('0.00'),
                    'total_stock': 0
                }
            
            category_stats[category_name]['product_count'] += 1
            category_stats[category_name]['total_price'] += product.price
            category_stats[category_name]['total_stock'] += product.stock_quantity
            
            # Price statistics
            total_price += product.price
            if min_price is None or product.price < min_price:
                min_price = product.price
            if max_price is None or product.price > max_price:
                max_price = product.price
            
            # Inventory value
            total_inventory_value += product.price * product.stock_quantity
        
        # Format category stats
        formatted_category_stats = []
        for category_name, stats in category_stats.items():
            avg_price = stats['total_price'] / stats['product_count'] if stats['product_count'] > 0 else Decimal('0.00')
            formatted_category_stats.append({
                'category_name': category_name,
                'product_count': stats['product_count'],
                'avg_price': float(avg_price),
                'total_stock': stats['total_stock']
            })
        
        # Calculate average price
        avg_price = total_price / total_products if total_products > 0 else Decimal('0.00')
        
        # Stock alerts
        low_stock_threshold = 10
        low_stock_count = products.filter(
            stock_quantity__lte=low_stock_threshold,
            stock_quantity__gt=0
        ).count()
        
        zero_stock_count = products.filter(stock_quantity=0).count()
        
        return Response({
            'status': 'success',
            'data': {
                'summary': {
                    'total_products': total_products,
                    'in_stock_products': in_stock_products,
                    'out_of_stock_products': out_of_stock_products,
                    'low_stock_products': low_stock_count,
                    'zero_stock_products': zero_stock_count
                },
                'price_statistics': {
                    'avg_price': float(avg_price),
                    'min_price': float(min_price) if min_price else 0,
                    'max_price': float(max_price) if max_price else 0,
                    'total_inventory_value': float(total_inventory_value)
                },
                'category_distribution': formatted_category_stats,
                'stock_alerts': {
                    'low_stock_threshold': low_stock_threshold,
                    'low_stock_count': low_stock_count,
                    'zero_stock_count': zero_stock_count
                }
            }
        })

    @swagger_auto_schema(
        method='get',
        operation_description="Get merchant dashboard summary",
        responses={200: openapi.Schema(type=openapi.TYPE_OBJECT)}
    )
    @action(detail=True, methods=['get'], url_path='dashboard')
    def merchant_dashboard(self, request, merchant_id=None):
        """Get merchant dashboard summary"""
        merchant = self.get_object()
        
        # Get all products
        products = Product.objects.filter(merchant=merchant, is_active=True)
        
        # Quick stats
        total_products = products.count()
        total_categories = products.values('category').distinct().count()
        
        # Calculate total stock value
        total_stock_value = Decimal('0.00')
        for product in products:
            total_stock_value += product.price * product.stock_quantity
        
        # Recent products
        recent_products = products.order_by('-created_at')[:5]
        
        # Low stock alerts
        low_stock_products = products.filter(
            stock_quantity__lte=10,
            stock_quantity__gt=0
        ).order_by('stock_quantity')[:5]
        
        recent_serializer = ProductListSerializer(recent_products, many=True)
        low_stock_serializer = ProductListSerializer(low_stock_products, many=True)
        
        return Response({
            'status': 'success',
            'data': {
                'quick_stats': {
                    'total_products': total_products,
                    'total_categories': total_categories,
                    'total_stock_value': float(total_stock_value)
                },
                'recent_products': recent_serializer.data,
                'low_stock_alerts': low_stock_serializer.data
            }
        })

    @swagger_auto_schema(
        method='get',
        operation_description="Search products across all merchants",
        manual_parameters=[
            openapi.Parameter('q', openapi.IN_QUERY, description="Search query", type=openapi.TYPE_STRING),
            openapi.Parameter('category', openapi.IN_QUERY, description="Filter by category", type=openapi.TYPE_STRING),
            openapi.Parameter('min_price', openapi.IN_QUERY, description="Minimum price", type=openapi.TYPE_NUMBER),
            openapi.Parameter('max_price', openapi.IN_QUERY, description="Maximum price", type=openapi.TYPE_NUMBER),
            openapi.Parameter('in_stock', openapi.IN_QUERY, description="Filter by stock status", type=openapi.TYPE_BOOLEAN),
        ],
        responses={200: ProductListSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], url_path='search-products')
    def search_products(self, request):
        """Search products across all merchants with filtering"""
        search_query = request.query_params.get('q', '')
        category = request.query_params.get('category')
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        in_stock = request.query_params.get('in_stock')
        
        products = Product.objects.filter(is_active=True)
        
        # Apply search
        if search_query:
            products = products.filter(
                Q(product_name__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        # Apply filters
        if category:
            products = products.filter(category__name__iexact=category)
        if in_stock is not None:
            products = products.filter(in_stock=in_stock.lower() == 'true')
        if min_price:
            try:
                products = products.filter(price__gte=float(min_price))
            except (TypeError, ValueError):
                return Response({
                    'status': 'error',
                    'message': 'Invalid min_price value'
                }, status=status.HTTP_400_BAD_REQUEST)
        if max_price:
            try:
                products = products.filter(price__lte=float(max_price))
            except (TypeError, ValueError):
                return Response({
                    'status': 'error',
                    'message': 'Invalid max_price value'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        products = products.order_by('-created_at')
        
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = ProductListSerializer(products, many=True)
        return Response({
            'status': 'success',
            'data': {
                'search_query': search_query,
                'total_results': products.count(),
                'products': serializer.data
            }
        })