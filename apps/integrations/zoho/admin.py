from django.contrib import admin
from .models import ZohoIntegration, ZohoSyncLog


@admin.register(ZohoIntegration)
class ZohoIntegrationAdmin(admin.ModelAdmin):
    list_display = ['status', 'api_domain', 'last_sync_at', 'last_error', 'updated_at']
    list_filter = ['status', 'last_sync_at']
    readonly_fields = ['created_at', 'updated_at', 'last_sync_at']
    
    fieldsets = (
        ('Connection Details', {
            'fields': ('client_id', 'client_secret', 'refresh_token', 'api_domain')
        }),
        ('Token Management', {
            'fields': ('access_token', 'token_expiry')
        }),
        ('Status', {
            'fields': ('status', 'last_sync_at', 'last_error')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    actions = ['test_connection']
    
    def test_connection(self, request, queryset):
        integration = queryset.first()
        if integration:
            try:
                from services.integrations.zoho_service import ZohoService
                service = ZohoService()
                is_valid = service.test_connection()
                if is_valid:
                    self.message_user(request, "Connection test successful")
                else:
                    self.message_user(request, "Connection test failed", level='error')
            except Exception as e:
                self.message_user(request, f"Connection test error: {str(e)}", level='error')
    test_connection.short_description = "Test Zoho connection"


@admin.register(ZohoSyncLog)
class ZohoSyncLogAdmin(admin.ModelAdmin):
    list_display = ['entity_type', 'entity_id', 'zoho_entity_id', 'direction', 'status', 'duration_seconds', 'created_at']
    list_filter = ['entity_type', 'direction', 'status', 'created_at']
    search_fields = ['entity_id', 'zoho_entity_id', 'error_message']
    readonly_fields = ['created_at', 'started_at', 'completed_at', 'duration_seconds']
    
    fieldsets = (
        ('Entity Information', {
            'fields': ('entity_type', 'entity_id', 'zoho_entity_id', 'direction')
        }),
        ('Sync Status', {
            'fields': ('status', 'error_message', 'retry_count')
        }),
        ('Data', {
            'fields': ('request_data', 'response_data')
        }),
        ('Performance', {
            'fields': ('started_at', 'completed_at', 'duration_seconds')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )
