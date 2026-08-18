from rest_framework import serializers
from .models import Contact


class ContactSerializer(serializers.ModelSerializer):
    """
    Serializer for Contact model.
    """
    company_name = serializers.CharField(source='company.name', read_only=True)
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = Contact
        fields = [
            'id', 'company', 'company_name', 'first_name', 'last_name', 'full_name',
            'job_title', 'email', 'phone', 'linkedin_url', 'source', 
            'verified', 'is_decision_maker', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
