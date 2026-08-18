from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WebsiteEnrichmentViewSet, CompanyDataViewSet

router = DefaultRouter()
router.register(r'enrichments', WebsiteEnrichmentViewSet, basename='website-enrichment')
router.register(r'structured-data', CompanyDataViewSet, basename='company-data')

urlpatterns = [
    path('', include(router.urls)),
]
