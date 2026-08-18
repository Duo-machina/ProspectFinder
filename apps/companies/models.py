from django.db import models
from django.db.models import Q


class Company(models.Model):
    """
    Company stores organization information and canonical identities.
    The domain field is the primary deduplication key.
    """

    name = models.CharField(max_length=255)
    legal_name = models.CharField(max_length=255, blank=True)

    # Domain is the primary deduplication key
    domain = models.CharField(max_length=255, unique=True, null=True, blank=True)

    # Classification
    industry = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)

    # Target client segment (null if not yet classified or not a priority segment)
    segment = models.ForeignKey(
        'segments.TargetSegment',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='companies',
        help_text="Target client segment this company belongs to"
    )

    # Pluggedspace Opportunity Score (100-point model, alongside the 20-point Lead.score)
    opportunity_score = models.IntegerField(
        null=True,
        blank=True,
        help_text="Pluggedspace Opportunity Score (0-100)"
    )
    scoring_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text="Opportunity Score factor breakdown (ICP match, buying trigger, etc.)"
    )

    # Company size
    employee_count = models.IntegerField(null=True, blank=True)
    revenue_estimate = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Estimated annual revenue in local currency"
    )

    # Description and metadata
    description = models.TextField(blank=True)
    linkedin_url = models.URLField(max_length=2000, blank=True)

    # Contact information
    phone = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)

    # Verification status
    website_verified = models.BooleanField(default=False)
    last_enriched_at = models.DateTimeField(null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['domain']),
            models.Index(fields=['industry']),
            models.Index(fields=['country']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['segment']),
        ]

    def __str__(self):
        return f"{self.name} ({self.domain or 'No domain'})"

    def should_enrich(self, cache_days=30):
        """
        Check if company should be enriched based on cache period.
        """
        if not self.last_enriched_at:
            return True

        from django.utils import timezone
        from datetime import timedelta
        cache_period = timedelta(days=cache_days)

        return timezone.now() - self.last_enriched_at > cache_period

    def get_primary_contact(self):
        """Get the primary decision-maker contact for this company"""
        contacts = self.contacts.filter(verified=True).exclude(email='')
        return contacts.filter(
            Q(is_decision_maker=True)
            | Q(job_title__icontains='chief')
            | Q(job_title__icontains='ceo')
            | Q(job_title__icontains='coo')
            | Q(job_title__icontains='cto')
            | Q(job_title__icontains='founder')
            | Q(job_title__icontains='owner')
            | Q(job_title__icontains='director')
            | Q(job_title__icontains='head')
        ).first()