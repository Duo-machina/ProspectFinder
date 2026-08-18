from django.contrib import admin
from .models import TargetSegment


@admin.register(TargetSegment)
class TargetSegmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'key', 'priority_rank', 'priority', 'weave_potential', 'updated_at']
    list_filter = ['priority_rank']
    search_fields = ['name', 'key', 'description']
    ordering = ['priority_rank', 'name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Basic Information', {
            'fields': ('key', 'name', 'priority_rank', 'priority', 'weave_potential')
        }),
        ('ICP Definition', {
            'fields': ('icp', 'description')
        }),
        ('Pain Points & Signals', {
            'fields': ('pain_points', 'buying_signals')
        }),
        ('Buyers', {
            'fields': ('buyers',)
        }),
        ('Offers', {
            'fields': ('primary_offers', 'expansion_offers')
        }),
        ('Search & Industries', {
            'fields': ('search_queries', 'industries')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    actions = ['reload_from_services']

    def reload_from_services(self, request, queryset):
        """Re-sync selected segments from the source-of-truth service definitions."""
        created, updated = TargetSegment.load_from_services()
        self.message_user(
            request,
            f"Synced segments from services: {created} created, {updated} updated."
        )
    reload_from_services.short_description = "Re-sync from services/target_segments.py"