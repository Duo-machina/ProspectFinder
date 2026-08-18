from django.contrib import admin
from .models import WebsiteEnrichment, CompanyData


@admin.register(WebsiteEnrichment)
class WebsiteEnrichmentAdmin(admin.ModelAdmin):
    list_display = ['company', 'url', 'status', 'pages_crawled', 'duration_seconds', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['company__name', 'url']
    readonly_fields = ['created_at', 'started_at', 'completed_at', 'duration_seconds']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('company', 'url', 'status')
        }),
        ('Crawling Results', {
            'fields': ('pages_crawled', 'pages_analyzed')
        }),
        ('Extracted Content', {
            'fields': ('homepage_content', 'about_content', 'services_content', 
                      'careers_content', 'contact_content')
        }),
        ('Performance Tracking', {
            'fields': ('started_at', 'completed_at', 'duration_seconds', 'error_message')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )


@admin.register(CompanyData)
class CompanyDataAdmin(admin.ModelAdmin):
    list_display = ['company', 'team_size_estimate', 'has_careers_page', 'has_blog', 'last_analyzed_at']
    list_filter = ['has_careers_page', 'has_blog', 'last_analyzed_at']
    search_fields = ['company__name', 'business_description']
    readonly_fields = ['last_analyzed_at']
    
    fieldsets = (
        ('Business Information', {
            'fields': ('business_description', 'services_offered', 'products_offered')
        }),
        ('Team Information', {
            'fields': ('team_size_estimate', 'key_personnel')
        }),
        ('Technology Signals', {
            'fields': ('technologies_used', 'technology_stack')
        }),
        ('Operational Signals', {
            'fields': ('has_careers_page', 'open_positions', 'has_blog', 'has_news_section')
        }),
        ('Contact Information', {
            'fields': ('contact_methods',)
        }),
        ('Analysis', {
            'fields': ('last_analyzed_at',)
        }),
    )
