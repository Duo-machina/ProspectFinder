from rest_framework import viewsets
from .models import Evidence, SignalConfiguration
from .serializers import EvidenceSerializer, SignalConfigurationSerializer


class EvidenceViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing evidence.
    """
    queryset = Evidence.objects.select_related('company').all()
    serializer_class = EvidenceSerializer
    filterset_fields = ['company', 'evidence_type']
    search_fields = ['company__name', 'title', 'description']
    ordering_fields = ['discovered_at', 'evidence_date', 'confidence']
    ordering = ['-discovered_at']


class SignalConfigurationViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing signal configurations.
    """
    queryset = SignalConfiguration.objects.all()
    serializer_class = SignalConfigurationSerializer
    filterset_fields = ['active']
    search_fields = ['signal_type']
    ordering = ['signal_type']
