from django.urls import path, include
from rest_framework import routers
from .views import ProductViewSet, PublicProductViewSet, CategoryViewSet

# Router for authenticated endpoints
router = routers.DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'categories', CategoryViewSet, basename='category')

# Public endpoints router
public_router = routers.DefaultRouter()
public_router.register(r'products', PublicProductViewSet, basename='public-product')
public_router.register(r'categories', CategoryViewSet, basename='public-category')

urlpatterns = [
    path('', include(router.urls)),
    path('public/', include(public_router.urls)),
]