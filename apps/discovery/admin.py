from django.contrib import admin
from .models import SearchJob, SearchResult


@admin.register(SearchJob)
class SearchJobAdmin(admin.ModelAdmin):
    list_display = ['campaign', 'query', 'provider', 'status', 'results_count', 'duration_seconds', 'created_at']
    list_filter = ['status', 'provider', 'created_at']
    search_fields = ['query', 'campaign__name']
    readonly_fields = ['created_at', 'started_at', 'completed_at', 'duration_seconds']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('campaign', 'query', 'provider')
        }),
        ('Execution Details', {
            'fields': ('status', 'results_count', 'error_message', 'retry_count')
        }),
        ('Performance Tracking', {
            'fields': ('started_at', 'completed_at', 'duration_seconds')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )


@admin.register(SearchResult)
class SearchResultAdmin(admin.ModelAdmin):
    list_display = ['title', 'search_job', 'processed', 'published_date', 'created_at']
    list_filter = ['processed', 'published_date', 'created_at']
    search_fields = ['title', 'url', 'snippet']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Result Data', {
            'fields': ('search_job', 'title', 'url', 'snippet')
        }),
        ('Metadata', {
            'fields': ('source', 'published_date', 'processed')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        }),
    )
