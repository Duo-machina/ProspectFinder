from rest_framework import serializers
from .models import Company


class CompanySerializer(serializers.ModelSerializer):
    """
    Serializer for Company model.
    """
    
    class Meta:
        model = Company
        fields = [
            'id', 'name', 'legal_name', 'domain', 'industry', 'country', 'city',
            'employee_count', 'revenue_estimate', 'description', 'linkedin_url',
            'phone', 'email', 'website_verified', 'last_enriched_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'last_enriched_at']
