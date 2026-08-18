from django.contrib import admin
from .models import Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'company', 'job_title', 'email', 'is_decision_maker', 'verified', 'source']
    list_filter = ['is_decision_maker', 'verified', 'source', 'job_title']
    search_fields = ['first_name', 'last_name', 'email', 'job_title', 'company__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('company', 'first_name', 'last_name', 'job_title')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'linkedin_url')
        }),
        ('Classification', {
            'fields': ('is_decision_maker', 'source', 'verified')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
