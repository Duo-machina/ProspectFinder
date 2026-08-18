from django.contrib import admin
from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'domain', 'industry', 'segment', 'country', 'employee_count', 'opportunity_score', 'website_verified', 'last_enriched_at']
    list_filter = ['industry', 'country', 'website_verified', 'segment']
    search_fields = ['name', 'legal_name', 'domain', 'description']
    readonly_fields = ['created_at', 'updated_at', 'last_enriched_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'legal_name', 'domain')
        }),
        ('Classification', {
            'fields': ('industry', 'country', 'city')
        }),
        ('Target Segment & Scoring', {
            'fields': ('segment', 'opportunity_score', 'scoring_breakdown')
        }),
        ('Company Size', {
            'fields': ('employee_count', 'revenue_estimate')
        }),
        ('Description & Links', {
            'fields': ('description', 'linkedin_url')
        }),
        ('Contact Information', {
            'fields': ('phone', 'email')
        }),
        ('Verification', {
            'fields': ('website_verified', 'last_enriched_at')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
