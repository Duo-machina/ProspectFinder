from rest_framework import serializers
from .models import Campaign


class CampaignSerializer(serializers.ModelSerializer):
    """
    Serializer for Campaign model.
    """
    
    class Meta:
        model = Campaign
        fields = [
            'id', 'name', 'description', 'industry', 'segment', 'locations',
            'company_size_min', 'company_size_max', 'search_terms',
            'pain_points', 'buying_signals', 'target_roles', 'solutions',
            'minimum_score', 'max_results', 'status', 'created_at',
            'updated_at', 'started_at', 'completed_at',
            'total_companies_found', 'total_leads_generated', 'total_leads_approved'
        ]
        read_only_fields = [
            'created_at', 'updated_at', 'started_at', 'completed_at',
            'total_companies_found', 'total_leads_generated', 'total_leads_approved'
        ]
    
    def validate_minimum_score(self, value):
        if value < 0 or value > 20:
            raise serializers.ValidationError("Score must be between 0 and 20")
        return value
    
    def validate_max_results(self, value):
        if value < 1 or value > 1000:
            raise serializers.ValidationError("Max results must be between 1 and 1000")
        return value
