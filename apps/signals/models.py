from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.companies.models import Company


class Evidence(models.Model):
    """
    Evidence stores buying signals and company information.
    This is one of the most important tables - it makes lead scores explainable.
    """
    
    EVIDENCE_TYPES = [
        ('expansion', 'Expansion'),
        ('hiring', 'Hiring'),
        ('new_product', 'New Product'),
        ('new_branch', 'New Branch'),
        ('funding', 'Funding'),
        ('compliance', 'Compliance'),
        ('technology', 'Technology'),
        ('customer_support', 'Customer Support'),
        ('manual_process', 'Manual Process'),
        ('multi_location', 'Multi Location'),
        ('partnership', 'Partnership'),
        ('acquisition', 'Acquisition'),
        ('regulatory', 'Regulatory'),
        ('contract', 'Major Contract'),
        ('other', 'Other'),
    ]
    
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='evidence'
    )
    
    evidence_type = models.CharField(
        max_length=50,
        choices=EVIDENCE_TYPES,
        help_text="Type of buying signal or evidence"
    )
    
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(help_text="Detailed description of the evidence")
    
    # Source information
    source_url = models.URLField(max_length=2000, help_text="URL where evidence was found")
    source_name = models.CharField(max_length=100, blank=True, help_text="Name of source (website, news, etc.)")
    
    # Confidence and verification
    confidence = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Confidence score (0.0 to 1.0)"
    )
    
    # Timestamps
    discovered_at = models.DateTimeField(auto_now_add=True)
    evidence_date = models.DateField(null=True, blank=True, help_text="Date of the actual evidence/event")
    
    class Meta:
        ordering = ['-discovered_at']
        indexes = [
            models.Index(fields=['company']),
            models.Index(fields=['evidence_type']),
            models.Index(fields=['-discovered_at']),
        ]
    
    def __str__(self):
        return f"{self.evidence_type} - {self.company.name}"
    
    def is_recent(self, days=90):
        """
        Check if evidence is recent (within specified days).
        """
        from django.utils import timezone
        from datetime import timedelta
        
        if not self.evidence_date:
            return True
        
        return (timezone.now().date() - self.evidence_date) <= timedelta(days=days)


class SignalConfiguration(models.Model):
    """
    Configuration for signal detection rules and keywords.
    """
    
    signal_type = models.CharField(max_length=50, unique=True)
    keywords = models.JSONField(default=list, help_text="Keywords that indicate this signal")
    phrases = models.JSONField(default=list, help_text="Phrases that indicate this signal")
    weight = models.FloatField(
        default=1.0,
        help_text="Weight for scoring calculations"
    )
    active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['signal_type']
    
    def __str__(self):
        return self.signal_type
