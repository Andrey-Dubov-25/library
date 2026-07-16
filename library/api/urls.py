from django.urls import include, path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from rest_framework.routers import DefaultRouter

from .views import LibraryViewSet, StockViewSet, RebalanceView


schema_view = get_schema_view(
    openapi.Info(
        title='Library API',
        default_version='v1',
        description='Документация для проекта Library',
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


router = DefaultRouter()
router.register(r'libraries', LibraryViewSet, basename='library')
router.register(r'stocks', StockViewSet, basename='stock')

urlpatterns = [
    path('', include(router.urls)),
    path('rebalance/', RebalanceView.as_view())
]

urlpatterns += [
    path(
        'swagger/',
        schema_view.with_ui('swagger', cache_timeout=0),
        name='schema-swagger-ui'
    )
]
