from django.urls import path, include
from rest_framework import routers
from .views import MerchantViewSet

router = routers.DefaultRouter()
router.register(r'merchants', MerchantViewSet, basename='merchant')

urlpatterns = [
    path('', include(router.urls)),
]