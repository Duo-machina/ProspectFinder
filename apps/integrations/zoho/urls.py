from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ZohoIntegrationViewSet, ZohoSyncLogViewSet

router = DefaultRouter()
router.register(r'integration', ZohoIntegrationViewSet, basename='zoho-integration')
router.register(r'sync-logs', ZohoSyncLogViewSet, basename='zoho-sync-log')

urlpatterns = [
    path('', include(router.urls)),
]
