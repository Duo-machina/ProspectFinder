from django.contrib import admin
from .models import AuditLog, SystemEvent


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action_type', 'entity_type', 'entity_id', 'success', 'created_at']
    list_filter = ['action_type', 'entity_type', 'success', 'created_at']
    search_fields = ['user__username', 'description', 'entity_id']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'action_type', 'entity_type', 'entity_id', 'description')
        }),
        ('Request Information', {
            'fields': ('ip_address', 'user_agent')
        }),
        ('Changes', {
            'fields': ('old_values', 'new_values')
        }),
        ('Result', {
            'fields': ('success', 'error_message')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )


@admin.register(SystemEvent)
class SystemEventAdmin(admin.ModelAdmin):
    list_display = ['event_type', 'source', 'title', 'resolved', 'created_at']
    list_filter = ['event_type', 'source', 'resolved', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'resolved_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('event_type', 'source', 'title', 'description')
        }),
        ('Context', {
            'fields': ('context',)
        }),
        ('Resolution', {
            'fields': ('resolved', 'resolved_at', 'resolution_notes')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )
    
    actions = ['mark_resolved']
    
    def mark_resolved(self, request, queryset):
        queryset.update(resolved=True)
        self.message_user(request, f"Marked {queryset.count()} events as resolved")
    mark_resolved.short_description = "Mark selected events as resolved"
