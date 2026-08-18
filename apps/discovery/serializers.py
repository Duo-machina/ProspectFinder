from rest_framework import serializers
from .models import SearchJob, SearchResult


class SearchJobSerializer(serializers.ModelSerializer):
    """
    Serializer for SearchJob model.
    """
    campaign_name = serializers.CharField(source='campaign.name', read_only=True)
    
    class Meta:
        model = SearchJob
        fields = [
            'id', 'campaign', 'campaign_name', 'query', 'provider', 'status',
            'results_count', 'error_message', 'retry_count', 'started_at',
            'completed_at', 'duration_seconds', 'created_at'
        ]
        read_only_fields = ['created_at', 'started_at', 'completed_at', 'duration_seconds']


class SearchResultSerializer(serializers.ModelSerializer):
    """
    Serializer for SearchResult model.
    """
    campaign_name = serializers.SerializerMethodField()
    
    class Meta:
        model = SearchResult
        fields = [
            'id', 'search_job', 'campaign_name', 'title', 'url', 'snippet',
            'source', 'published_date', 'processed', 'created_at'
        ]
        read_only_fields = ['created_at']
    
    def get_campaign_name(self, obj):
        return obj.search_job.campaign.name
