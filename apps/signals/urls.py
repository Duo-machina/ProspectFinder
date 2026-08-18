from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EvidenceViewSet, SignalConfigurationViewSet

router = DefaultRouter()
router.register(r'evidence', EvidenceViewSet, basename='evidence')
router.register(r'configurations', SignalConfigurationViewSet, basename='signal-configuration')

urlpatterns = [
    path('', include(router.urls)),
]
