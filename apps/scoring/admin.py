from django.contrib import admin
from .models import Lead, LeadFeedback


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['company', 'campaign', 'score', 'status', 'recommended_solution', 'created_at']
    list_filter = ['status', 'campaign', 'recommended_solution']
    search_fields = ['company__name', 'identified_problem', 'recommended_solution']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('campaign', 'company', 'primary_contact', 'status')
        }),
        ('Lead Scoring', {
            'fields': ('score', 'problem_fit', 'company_fit', 'decision_maker_fit', 
                      'timing_fit', 'confidence_multiplier')
        }),
        ('Qualification Details', {
            'fields': ('identified_problem', 'recommended_solution', 'outreach_angle')
        }),
        ('Integration', {
            'fields': ('zoho_lead_id',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    actions = ['approve_leads', 'reject_leads']
    
    def approve_leads(self, request, queryset):
        for lead in queryset.filter(status__in=['new', 'scored', 'qualified']):
            lead.approve()
        self.message_user(request, f"Approved {queryset.count()} leads")
    approve_leads.short_description = "Approve selected leads"
    
    def reject_leads(self, request, queryset):
        for lead in queryset:
            lead.reject()
        self.message_user(request, f"Rejected {queryset.count()} leads")
    reject_leads.short_description = "Reject selected leads"


@admin.register(LeadFeedback)
class LeadFeedbackAdmin(admin.ModelAdmin):
    list_display = ['lead', 'outcome', 'deal_value', 'sales_cycle_days', 'created_at']
    list_filter = ['outcome', 'created_at']
    search_fields = ['lead__company__name', 'reasons']
    readonly_fields = ['created_at', 'updated_at']
