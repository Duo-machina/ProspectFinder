from rest_framework import viewsets
from .models import TargetSegment
from .serializers import TargetSegmentSerializer


class TargetSegmentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing target client segments.
    Segments are normally seeded from services/target_segments.py via
    `python manage.py seed_segments`, but CRUD is exposed here for admin/ops.
    """
    queryset = TargetSegment.objects.all()
    serializer_class = TargetSegmentSerializer
    filterset_fields = ['key', 'priority_rank']
    search_fields = ['name', 'key', 'description']
    ordering_fields = ['priority_rank', 'name', 'created_at']
    ordering = ['priority_rank', 'name']