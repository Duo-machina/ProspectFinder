from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Campaign(models.Model):
    """
    Campaign defines lead discovery parameters.
    Example: "Find logistics companies in Nigeria with automation opportunities."
    """

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('paused', 'Paused'),
        ('archived', 'Archived'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # Target parameters
    industry = models.CharField(max_length=100, help_text="Primary industry to target")
    locations = models.JSONField(default=list, help_text="List of locations to search")

    # Optional target segment (auto-populates search terms, pain points, etc.)
    segment = models.ForeignKey(
        'segments.TargetSegment',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='campaigns',
        help_text="Optional target segment; auto-fills search/pain/solution/role defaults"
    )

    # Company size filters
    company_size_min = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    company_size_max = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1)])

    # Search parameters
    search_terms = models.JSONField(default=list, help_text="Custom search terms")
    pain_points = models.JSONField(default=list, help_text="Pain points to look for")
    buying_signals = models.JSONField(default=list, help_text="Buying signals to target")
    target_roles = models.JSONField(default=list, help_text="Decision maker roles to find")
    solutions = models.JSONField(default=list, help_text="Solutions or offerings to pitch")

    # Scoring threshold
    minimum_score = models.IntegerField(
        default=12,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        help_text="Minimum lead score (0-20)"
    )

    # Results limit
    max_results = models.IntegerField(
        default=100,
        validators=[MinValueValidator(1), MaxValueValidator(1000)],
        help_text="Maximum number of results to return"
    )

    # Status and metadata
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Statistics
    total_companies_found = models.IntegerField(default=0)
    total_leads_generated = models.IntegerField(default=0)
    total_leads_approved = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['industry']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['segment']),
        ]

    def __str__(self):
        return self.name

    def start_campaign(self):
        """Mark campaign as started"""
        from django.utils import timezone
        self.status = 'running'
        self.started_at = timezone.now()
        self.save()

    def reset_for_rerun(self):
        """Reset campaign state for a fresh execution run."""
        from django.utils import timezone
        self.status = 'running'
        self.started_at = timezone.now()
        self.completed_at = None
        self.total_companies_found = 0
        self.total_leads_generated = 0
        self.total_leads_approved = 0
        self.save()

    def complete_campaign(self):
        """Mark campaign as completed"""
        from django.utils import timezone
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()