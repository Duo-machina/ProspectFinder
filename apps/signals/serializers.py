from rest_framework import serializers
from .models import Evidence, SignalConfiguration


class EvidenceSerializer(serializers.ModelSerializer):
    """
    Serializer for Evidence model.
    """
    company_name = serializers.CharField(source='company.name', read_only=True)
    
    class Meta:
        model = Evidence
        fields = [
            'id', 'company', 'company_name', 'evidence_type', 'title', 'description',
            'source_url', 'source_name', 'confidence', 'discovered_at', 'evidence_date'
        ]
        read_only_fields = ['discovered_at']


class SignalConfigurationSerializer(serializers.ModelSerializer):
    """
    Serializer for SignalConfiguration model.
    """
    
    class Meta:
        model = SignalConfiguration
        fields = [
            'id', 'signal_type', 'keywords', 'phrases', 'weight', 'active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
