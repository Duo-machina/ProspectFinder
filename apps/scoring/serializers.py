from rest_framework import serializers
from .models import Lead, LeadFeedback


class LeadSerializer(serializers.ModelSerializer):
    """
    Serializer for Lead model.
    """
    company_name = serializers.CharField(source='company.name', read_only=True)
    campaign_name = serializers.CharField(source='campaign.name', read_only=True)
    contact_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Lead
        fields = [
            'id', 'campaign', 'campaign_name', 'company', 'company_name', 
            'primary_contact', 'contact_name', 'score', 'problem_fit', 
            'company_fit', 'decision_maker_fit', 'timing_fit', 
            'confidence_multiplier', 'identified_problem', 'recommended_solution',
            'outreach_angle', 'status', 'zoho_lead_id', 'hubspot_contact_id',
            'crm_lead_id', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_contact_name(self, obj):
        return obj.primary_contact.full_name if obj.primary_contact else None


class LeadFeedbackSerializer(serializers.ModelSerializer):
    """
    Serializer for LeadFeedback model.
    """
    company_name = serializers.SerializerMethodField()
    
    class Meta:
        model = LeadFeedback
        fields = [
            'id', 'lead', 'company_name', 'outcome', 'deal_value', 'deal_currency',
            'reasons', 'actual_solution', 'sales_cycle_days', 'predicted_conversion',
            'actual_conversion', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_company_name(self, obj):
        return obj.lead.company.name
