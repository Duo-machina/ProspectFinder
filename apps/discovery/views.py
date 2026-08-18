from rest_framework import viewsets
from .models import SearchJob, SearchResult
from .serializers import SearchJobSerializer, SearchResultSerializer


class SearchJobViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing search jobs.
    """
    queryset = SearchJob.objects.select_related('campaign').all()
    serializer_class = SearchJobSerializer
    filterset_fields = ['campaign', 'status', 'provider']
    search_fields = ['query', 'campaign__name']
    ordering_fields = ['created_at', 'started_at']
    ordering = ['-created_at']


class SearchResultViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing search results.
    """
    queryset = SearchResult.objects.select_related('search_job').all()
    serializer_class = SearchResultSerializer
    filterset_fields = ['search_job', 'processed']
    search_fields = ['title', 'url', 'snippet']
    ordering_fields = ['created_at', 'published_date']
    ordering = ['-created_at']
