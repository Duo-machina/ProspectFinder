from rest_framework import serializers
from .models import TargetSegment


class TargetSegmentSerializer(serializers.ModelSerializer):
    """Serializer for TargetSegment."""

    class Meta:
        model = TargetSegment
        fields = [
            'id', 'key', 'name', 'priority_rank', 'priority',
            'icp', 'pain_points', 'buying_signals', 'buyers',
            'primary_offers', 'expansion_offers', 'weave_potential',
            'search_queries', 'industries', 'description',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']