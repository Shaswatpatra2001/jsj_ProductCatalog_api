from django.urls import path, include
from rest_framework_nested import routers
from merchants.views import MerchantViewSet
from products.views import ProductViewSet, PublicProductViewSet, CategoryViewSet

# Main router for authenticated endpoints
router = routers.DefaultRouter()
router.register(r'merchants', MerchantViewSet, basename='merchant')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'categories', CategoryViewSet, basename='category')

# Public endpoints router
public_router = routers.DefaultRouter()
public_router.register(r'products', PublicProductViewSet, basename='public-product')
public_router.register(r'categories', CategoryViewSet, basename='public-category')

urlpatterns = [
    # Authenticated API routes
    path('', include(router.urls)),
    
    # Public API routes
    path('public/', include(public_router.urls)),
]