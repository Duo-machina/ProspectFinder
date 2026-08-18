from django.db import models
from apps.scoring.models import Lead


class OutreachDraft(models.Model):
    """
    OutreachDraft stores generated outreach messages for leads.
    The system drafts but does not automatically send messages.
    """
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('reviewed', 'Reviewed'),
        ('approved', 'Approved'),
        ('sent', 'Sent'),
        ('rejected', 'Rejected'),
    ]
    
    CHANNEL_CHOICES = [
        ('email', 'Email'),
        ('linkedin', 'LinkedIn'),
        ('phone', 'Phone'),
        ('whatsapp', 'WhatsApp'),
    ]
    
    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name='outreach_drafts'
    )
    
    # Draft content
    subject = models.CharField(max_length=500, blank=True)
    body = models.TextField()
    
    # Channel and metadata
    channel = models.CharField(max_length=50, choices=CHANNEL_CHOICES, default='email')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='draft')
    
    # AI generation metadata
    ai_generated = models.BooleanField(default=True)
    ai_model_used = models.CharField(max_length=100, blank=True)
    
    # Human review
    human_edited = models.BooleanField(default=False)
    review_notes = models.TextField(blank=True)
    
    # Sending information
    sent_at = models.DateTimeField(null=True, blank=True)
    sent_by = models.CharField(max_length=100, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['lead']),
            models.Index(fields=['status']),
            models.Index(fields=['channel']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Outreach for {self.lead.company.name} - {self.status}"
    
    def approve(self):
        """Approve outreach draft for sending"""
        self.status = 'approved'
        self.save()
    
    def mark_sent(self, sent_by=''):
        """Mark outreach as sent"""
        from django.utils import timezone
        self.status = 'sent'
        self.sent_at = timezone.now()
        self.sent_by = sent_by
        self.save()


class OutreachSequence(models.Model):
    """
    OutreachSequence defines multi-touch outreach sequences.
    """
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Sequence configuration
    total_touches = models.IntegerField(default=3)
    interval_days = models.IntegerField(default=3, help_text="Days between touches")
    
    # Channel strategy
    channels = models.JSONField(default=list, help_text="List of channels for each touch")
    
    # Templates
    templates = models.JSONField(default=dict, help_text="Message templates for each touch")
    
    # Metadata
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class OutreachActivity(models.Model):
    """
    OutreachActivity tracks all outreach activities and responses.
    """
    
    ACTIVITY_TYPES = [
        ('email_sent', 'Email Sent'),
        ('email_opened', 'Email Opened'),
        ('email_clicked', 'Email Clicked'),
        ('email_replied', 'Email Replied'),
        ('call_made', 'Call Made'),
        ('call_answered', 'Call Answered'),
        ('linkedin_message', 'LinkedIn Message'),
        ('linkedin_connection', 'LinkedIn Connection'),
        ('whatsapp_message', 'WhatsApp Message'),
    ]
    
    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name='activities'
    )
    
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPES)
    description = models.TextField(blank=True)
    
    # Channel information
    channel = models.CharField(max_length=50)
    direction = models.CharField(max_length=20, choices=[('outbound', 'Outbound'), ('inbound', 'Inbound')])
    
    # Response tracking
    responded = models.BooleanField(default=False)
    response_date = models.DateTimeField(null=True, blank=True)
    response_notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['lead']),
            models.Index(fields=['activity_type']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.activity_type} - {self.lead.company.name}"
