from django.db import models
from apps.campaigns.models import Campaign


class SearchJob(models.Model):
    """
    SearchJob tracks search execution for campaigns.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PROVIDER_CHOICES = [
        ('duckduckgo', 'DuckDuckGo (Free / No API Key)'),
        ('auto', 'Auto-Fallback (Smart Multi-Provider)'),
        ('tavily', 'Tavily'),
        ('serper', 'Serper'),
        ('google', 'Google Programmable Search'),
        ('bing', 'Bing Web Search'),
        ('serpapi', 'SerpAPI'),
    ]
    
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.CASCADE,
        related_name='search_jobs'
    )
    
    # Search parameters
    query = models.CharField(max_length=500)
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES, default='tavily')
    
    # Execution details
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    results_count = models.IntegerField(default=0)
    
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
            models.Index(fields=['campaign']),
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.query} - {self.status}"
    
    def mark_started(self):
        """Mark search job as started"""
        from django.utils import timezone
        self.status = 'running'
        self.started_at = timezone.now()
        self.save()
    
    def mark_completed(self, results_count):
        """Mark search job as completed"""
        from django.utils import timezone
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.results_count = results_count
        if self.started_at:
            self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()
    
    def mark_failed(self, error_message):
        """Mark search job as failed"""
        from django.utils import timezone
        self.status = 'failed'
        self.completed_at = timezone.now()
        self.error_message = error_message
        self.retry_count += 1
        if self.started_at:
            self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()


class SearchResult(models.Model):
    """
    SearchResult stores individual search results from search providers.
    """
    
    search_job = models.ForeignKey(
        SearchJob,
        on_delete=models.CASCADE,
        related_name='results'
    )
    
    # Result data
    title = models.CharField(max_length=500)
    url = models.URLField(max_length=2000)
    snippet = models.TextField(blank=True)
    
    # Additional metadata
    source = models.CharField(max_length=100, blank=True)
    published_date = models.DateField(null=True, blank=True)
    
    # Processing status
    processed = models.BooleanField(default=False, help_text="Whether this result has been processed for company extraction")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['search_job']),
            models.Index(fields=['processed']),
            models.Index(fields=['url']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.url}"
