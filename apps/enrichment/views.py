from rest_framework import viewsets
from .models import WebsiteEnrichment, CompanyData
from .serializers import WebsiteEnrichmentSerializer, CompanyDataSerializer


class WebsiteEnrichmentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing website enrichments.
    """
    queryset = WebsiteEnrichment.objects.select_related('company').all()
    serializer_class = WebsiteEnrichmentSerializer
    filterset_fields = ['company', 'status']
    search_fields = ['company__name', 'url']
    ordering_fields = ['created_at', 'started_at']
    ordering = ['-created_at']


class CompanyDataViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing company structured data.
    """
    queryset = CompanyData.objects.select_related('company').all()
    serializer_class = CompanyDataSerializer
    filterset_fields = ['company']
    search_fields = ['company__name', 'business_description']
    ordering_fields = ['last_analyzed_at']
    ordering = ['-last_analyzed_at']
