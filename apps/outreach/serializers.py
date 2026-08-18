from rest_framework import serializers
from .models import OutreachDraft, OutreachSequence, OutreachActivity


class OutreachDraftSerializer(serializers.ModelSerializer):
    """
    Serializer for OutreachDraft model.
    """
    company_name = serializers.SerializerMethodField()
    
    class Meta:
        model = OutreachDraft
        fields = [
            'id', 'lead', 'company_name', 'subject', 'body', 'channel', 'status',
            'ai_generated', 'ai_model_used', 'human_edited', 'review_notes',
            'sent_at', 'sent_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'sent_at']
    
    def get_company_name(self, obj):
        return obj.lead.company.name


class OutreachSequenceSerializer(serializers.ModelSerializer):
    """
    Serializer for OutreachSequence model.
    """
    
    class Meta:
        model = OutreachSequence
        fields = [
            'id', 'name', 'description', 'total_touches', 'interval_days',
            'channels', 'templates', 'active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class OutreachActivitySerializer(serializers.ModelSerializer):
    """
    Serializer for OutreachActivity model.
    """
    company_name = serializers.SerializerMethodField()
    
    class Meta:
        model = OutreachActivity
        fields = [
            'id', 'lead', 'company_name', 'activity_type', 'description',
            'channel', 'direction', 'responded', 'response_date',
            'response_notes', 'created_at'
        ]
        read_only_fields = ['created_at']
    
    def get_company_name(self, obj):
        return obj.lead.company.name
