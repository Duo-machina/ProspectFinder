from django.db import models


class ZohoIntegration(models.Model):
    """
    ZohoIntegration stores Zoho CRM connection details and sync status.
    """
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('error', 'Error'),
    ]
    
    # Connection details (stored securely - these should be in env vars in production)
    client_id = models.CharField(max_length=255, blank=True)
    client_secret = models.CharField(max_length=255, blank=True)
    refresh_token = models.CharField(max_length=500, blank=True)
    
    # Token management
    access_token = models.TextField(blank=True)
    token_expiry = models.DateTimeField(null=True, blank=True)
    
    # API domain
    api_domain = models.CharField(max_length=255, default='https://www.zohoapis.com')
    
    # Status
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='inactive')
    last_sync_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Zoho Integration"
        verbose_name_plural = "Zoho Integrations"
    
    def __str__(self):
        return f"Zoho Integration - {self.status}"
    
    def is_token_valid(self):
        """Check if access token is valid"""
        if not self.access_token or not self.token_expiry:
            return False
        
        from django.utils import timezone
        from datetime import timedelta
        
        # Consider token invalid if it expires within 5 minutes
        return timezone.now() < self.token_expiry - timedelta(minutes=5)


class ZohoSyncLog(models.Model):
    """
    ZohoSyncLog tracks all synchronization activities with Zoho CRM.
    """
    
    ENTITY_TYPES = [
        ('lead', 'Lead'),
        ('contact', 'Contact'),
        ('account', 'Account'),
        ('deal', 'Deal'),
    ]
    
    DIRECTIONS = [
        ('to_zoho', 'To Zoho'),
        ('from_zoho', 'From Zoho'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('error', 'Error'),
    ]
    
    entity_type = models.CharField(max_length=50, choices=ENTITY_TYPES)
    entity_id = models.CharField(max_length=100, help_text="Local entity ID")
    zoho_entity_id = models.CharField(max_length=100, blank=True, help_text="Zoho CRM entity ID")
    
    direction = models.CharField(max_length=20, choices=DIRECTIONS)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    
    # Request/Response data
    request_data = models.JSONField(default=dict, blank=True)
    response_data = models.JSONField(default=dict, blank=True)
    
    # Error handling
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    
    # Performance tracking
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.FloatField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['entity_type', 'entity_id']),
            models.Index(fields=['zoho_entity_id']),
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.entity_type} sync - {self.status}"
    
    def mark_started(self):
        """Mark sync as started"""
        from django.utils import timezone
        self.started_at = timezone.now()
        self.status = 'pending'
        self.save()
    
    def mark_success(self, zoho_entity_id, response_data):
        """Mark sync as successful"""
        from django.utils import timezone
        self.status = 'success'
        self.completed_at = timezone.now()
        self.zoho_entity_id = zoho_entity_id
        self.response_data = response_data
        if self.started_at:
            self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()
    
    def mark_error(self, error_message):
        """Mark sync as failed"""
        from django.utils import timezone
        self.status = 'error'
        self.completed_at = timezone.now()
        self.error_message = error_message
        self.retry_count += 1
        if self.started_at:
            self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()
