from django.contrib import admin
from .models import Evidence, SignalConfiguration


@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ['company', 'evidence_type', 'source_name', 'confidence', 'discovered_at', 'evidence_date']
    list_filter = ['evidence_type', 'discovered_at', 'evidence_date']
    search_fields = ['company__name', 'title', 'description']
    readonly_fields = ['discovered_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('company', 'evidence_type', 'title')
        }),
        ('Evidence Details', {
            'fields': ('description', 'source_url', 'source_name')
        }),
        ('Confidence & Timing', {
            'fields': ('confidence', 'evidence_date', 'discovered_at')
        }),
    )


@admin.register(SignalConfiguration)
class SignalConfigurationAdmin(admin.ModelAdmin):
    list_display = ['signal_type', 'weight', 'active']
    list_filter = ['active']
    search_fields = ['signal_type']
    readonly_fields = ['created_at', 'updated_at']
