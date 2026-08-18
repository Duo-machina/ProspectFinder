from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class AuditLog(models.Model):
    """
    AuditLog records all system actions for compliance and debugging.
    """
    
    ACTION_TYPES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
        ('export', 'Export'),
        ('sync', 'Sync'),
        ('search', 'Search'),
        ('enrich', 'Enrich'),
        ('score', 'Score'),
        ('approve', 'Approve'),
        ('reject', 'Reject'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs'
    )
    
    action_type = models.CharField(max_length=50, choices=ACTION_TYPES)
    entity_type = models.CharField(max_length=100, help_text="Type of entity affected")
    entity_id = models.CharField(max_length=100, blank=True, help_text="ID of entity affected")
    
    description = models.TextField(help_text="Human-readable description of the action")
    
    # Request information
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Changes (for update actions)
    old_values = models.JSONField(default=dict, blank=True)
    new_values = models.JSONField(default=dict, blank=True)
    
    # Result
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['action_type']),
            models.Index(fields=['entity_type', 'entity_id']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        user_str = self.user.username if self.user else 'System'
        return f"{user_str} - {self.action_type} - {self.entity_type}"


class SystemEvent(models.Model):
    """
    SystemEvent records significant system events and errors.
    """
    
    EVENT_TYPES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ]
    
    SOURCES = [
        ('discovery', 'Discovery'),
        ('enrichment', 'Enrichment'),
        ('scoring', 'Scoring'),
        ('integration', 'Integration'),
        ('celery', 'Celery'),
        ('api', 'API'),
        ('system', 'System'),
    ]
    
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    source = models.CharField(max_length=50, choices=SOURCES)
    
    title = models.CharField(max_length=255)
    description = models.TextField()
    
    # Context data
    context = models.JSONField(default=dict, blank=True)
    
    # Resolution
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['event_type']),
            models.Index(fields=['source']),
            models.Index(fields=['resolved']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.event_type} - {self.title}"
    
    def resolve(self, notes=''):
        """Mark event as resolved"""
        from django.utils import timezone
        self.resolved = True
        self.resolved_at = timezone.now()
        self.resolution_notes = notes
        self.save()
