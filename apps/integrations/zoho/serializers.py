from rest_framework import serializers
from .models import ZohoIntegration, ZohoSyncLog


class ZohoIntegrationSerializer(serializers.ModelSerializer):
    """
    Serializer for ZohoIntegration model.
    """
    
    class Meta:
        model = ZohoIntegration
        fields = [
            'id', 'client_id', 'client_secret', 'refresh_token', 'access_token',
            'token_expiry', 'api_domain', 'status', 'last_sync_at', 'last_error',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'last_sync_at']
        extra_kwargs = {
            'client_secret': {'write_only': True},
            'refresh_token': {'write_only': True},
            'access_token': {'write_only': True},
        }


class ZohoSyncLogSerializer(serializers.ModelSerializer):
    """
    Serializer for ZohoSyncLog model.
    """
    
    class Meta:
        model = ZohoSyncLog
        fields = [
            'id', 'entity_type', 'entity_id', 'zoho_entity_id', 'direction',
            'status', 'request_data', 'response_data', 'error_message',
            'retry_count', 'started_at', 'completed_at', 'duration_seconds',
            'created_at'
        ]
        read_only_fields = ['created_at', 'started_at', 'completed_at', 'duration_seconds']
