from django.db import models
from apps.companies.models import Company


class WebsiteEnrichment(models.Model):
    """
    WebsiteEnrichment tracks website crawling and analysis for companies.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('crawling', 'Crawling'),
        ('analyzing', 'Analyzing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='enrichments'
    )
    
    # Website information
    url = models.URLField(max_length=2000)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    
    # Crawling results
    pages_crawled = models.IntegerField(default=0)
    pages_analyzed = models.IntegerField(default=0)
    
    # Extracted content (stored as JSON for flexibility)
    homepage_content = models.JSONField(default=dict, blank=True)
    about_content = models.JSONField(default=dict, blank=True)
    services_content = models.JSONField(default=dict, blank=True)
    careers_content = models.JSONField(default=dict, blank=True)
    contact_content = models.JSONField(default=dict, blank=True)
    
    # Error handling
    error_message = models.TextField(blank=True)
    
    # Performance tracking
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.FloatField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company']),
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.company.name} - {self.url}"
    
    def mark_started(self):
        """Mark enrichment as started"""
        from django.utils import timezone
        self.status = 'crawling'
        self.started_at = timezone.now()
        self.save()
    
    def mark_completed(self):
        """Mark enrichment as completed"""
        from django.utils import timezone
        self.status = 'completed'
        self.completed_at = timezone.now()
        if self.started_at:
            self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()
    
    def mark_failed(self, error_message):
        """Mark enrichment as failed"""
        from django.utils import timezone
        self.status = 'failed'
        self.completed_at = timezone.now()
        self.error_message = error_message
        if self.started_at:
            self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()


class CompanyData(models.Model):
    """
    CompanyData stores structured extracted data from websites.
    """
    
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='structured_data'
    )
    
    # Business information
    business_description = models.TextField(blank=True)
    services_offered = models.JSONField(default=list, blank=True)
    products_offered = models.JSONField(default=list, blank=True)
    
    # Team information
    team_size_estimate = models.IntegerField(null=True, blank=True)
    key_personnel = models.JSONField(default=list, blank=True)
    
    # Technology signals
    technologies_used = models.JSONField(default=list, blank=True)
    technology_stack = models.JSONField(default=dict, blank=True)
    
    # Operational signals
    has_careers_page = models.BooleanField(default=False)
    open_positions = models.JSONField(default=list, blank=True)
    has_blog = models.BooleanField(default=False)
    has_news_section = models.BooleanField(default=False)
    
    # Contact information
    contact_methods = models.JSONField(default=dict, blank=True)
    
    # Last analysis
    last_analyzed_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-last_analyzed_at']
        indexes = [
            models.Index(fields=['company']),
            models.Index(fields=['-last_analyzed_at']),
        ]
    
    def __str__(self):
        return f"{self.company.name} - Structured Data"
