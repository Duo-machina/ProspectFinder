from django.contrib import admin
from .models import OutreachDraft, OutreachSequence, OutreachActivity


@admin.register(OutreachDraft)
class OutreachDraftAdmin(admin.ModelAdmin):
    list_display = ['lead', 'channel', 'status', 'ai_generated', 'sent_at', 'created_at']
    list_filter = ['status', 'channel', 'ai_generated', 'created_at']
    search_fields = ['lead__company__name', 'subject', 'body']
    readonly_fields = ['created_at', 'updated_at', 'sent_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('lead', 'channel', 'status')
        }),
        ('Content', {
            'fields': ('subject', 'body')
        }),
        ('AI Generation', {
            'fields': ('ai_generated', 'ai_model_used')
        }),
        ('Review', {
            'fields': ('human_edited', 'review_notes')
        }),
        ('Sending Information', {
            'fields': ('sent_at', 'sent_by')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    actions = ['approve_drafts', 'mark_as_sent']
    
    def approve_drafts(self, request, queryset):
        for draft in queryset.filter(status='draft'):
            draft.approve()
        self.message_user(request, f"Approved {queryset.count()} drafts")
    approve_drafts.short_description = "Approve selected drafts"
    
    def mark_as_sent(self, request, queryset):
        for draft in queryset:
            draft.mark_sent(request.user.username if request.user.is_authenticated else 'admin')
        self.message_user(request, f"Marked {queryset.count()} drafts as sent")
    mark_as_sent.short_description = "Mark selected drafts as sent"


@admin.register(OutreachSequence)
class OutreachSequenceAdmin(admin.ModelAdmin):
    list_display = ['name', 'total_touches', 'interval_days', 'active', 'created_at']
    list_filter = ['active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(OutreachActivity)
class OutreachActivityAdmin(admin.ModelAdmin):
    list_display = ['lead', 'activity_type', 'channel', 'direction', 'responded', 'created_at']
    list_filter = ['activity_type', 'channel', 'direction', 'responded', 'created_at']
    search_fields = ['lead__company__name', 'description']
    readonly_fields = ['created_at']
