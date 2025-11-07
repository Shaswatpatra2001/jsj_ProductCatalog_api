from django.urls import path, include
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from .schema import CustomSchemaGenerator

schema_view = get_schema_view(
    openapi.Info(
        title="JSJ Card Product Catalog API",
        default_version='v1',
        description="API for managing product catalogs in JSJ Card platform",
        contact=openapi.Contact(email="support@jsjcard.com"),
    ),
    public=True,
    generator_class=CustomSchemaGenerator,
)

urlpatterns = [
    # API Documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # Your existing API routes
    path('api/', include('jsj_product_catalog.api_urls')),
]