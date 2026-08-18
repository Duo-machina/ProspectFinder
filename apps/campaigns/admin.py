from django.contrib import admin
from .models import Campaign


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'status', 'minimum_score', 'total_leads_generated', 'created_at']
    list_filter = ['status', 'industry', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'started_at', 'completed_at', 
                       'total_companies_found', 'total_leads_generated', 'total_leads_approved']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'status')
        }),
        ('Target Parameters', {
            'fields': ('industry', 'segment', 'locations', 'company_size_min', 'company_size_max')
        }),
        ('Search Parameters', {
            'fields': ('search_terms', 'pain_points', 'buying_signals', 'target_roles', 'solutions')
        }),
        ('Scoring & Limits', {
            'fields': ('minimum_score', 'max_results')
        }),
        ('Statistics', {
            'fields': ('total_companies_found', 'total_leads_generated', 'total_leads_approved',
                      'created_at', 'updated_at', 'started_at', 'completed_at')
        }),
    )
    
    actions = ['start_selected_campaigns', 'pause_selected_campaigns']
    
    def start_selected_campaigns(self, request, queryset):
        for campaign in queryset.filter(status='draft'):
            campaign.start_campaign()
        self.message_user(request, f"Started {queryset.count()} campaigns")
    start_selected_campaigns.short_description = "Start selected campaigns"
    
    def pause_selected_campaigns(self, request, queryset):
        queryset.update(status='paused')
        self.message_user(request, f"Paused {queryset.count()} campaigns")
    pause_selected_campaigns.short_description = "Pause selected campaigns"
