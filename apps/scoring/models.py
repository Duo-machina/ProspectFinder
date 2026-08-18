from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.campaigns.models import Campaign
from apps.companies.models import Company
from apps.contacts.models import Contact


class Lead(models.Model):
    """
    Lead represents a qualified prospect that has been scored.
    A company isn't automatically a lead - it must go through the scoring process.
    """
    
    STATUS_CHOICES = [
        ('new', 'New'),
        ('researching', 'Researching'),
        ('enriched', 'Enriched'),
        ('scored', 'Scored'),
        ('qualified', 'Qualified'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('zoho_synced', 'Zoho Synced'),
        ('hubspot_synced', 'HubSpot Synced'),
        ('crm_synced', 'CRM Synced'),
        ('opportunity', 'Opportunity'),
        ('won', 'Won'),
        ('lost', 'Lost'),
        ('nurture', 'Nurture'),
    ]
    
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.CASCADE,
        related_name='leads'
    )
    
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='leads'
    )
    
    primary_contact = models.ForeignKey(
        Contact,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='primary_leads'
    )
    
    # Lead scoring (20-point model)
    score = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        help_text="Total lead score (0-20)"
    )
    
    # Individual scoring components
    problem_fit = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text="Problem fit score (0-5)"
    )
    company_fit = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text="Company fit score (0-5)"
    )
    decision_maker_fit = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text="Decision maker fit score (0-5)"
    )
    timing_fit = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text="Timing fit score (0-5)"
    )
    
    # Confidence multiplier
    confidence_multiplier = models.FloatField(
        default=1.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Evidence confidence multiplier (0.0 to 1.0)"
    )
    
    # Lead qualification details
    identified_problem = models.TextField(blank=True, help_text="Identified problem statement")
    recommended_solution = models.CharField(max_length=255, blank=True, help_text="Recommended solution or offering")
    outreach_angle = models.TextField(blank=True, help_text="Suggested outreach angle")
    
    # Status and integration
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='new')
    zoho_lead_id = models.CharField(max_length=100, blank=True, help_text="Zoho CRM lead ID")
    hubspot_contact_id = models.CharField(max_length=100, blank=True, help_text="HubSpot CRM contact ID")
    crm_lead_id = models.CharField(max_length=100, blank=True, help_text="External CRM record ID")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-score', '-created_at']
        indexes = [
            models.Index(fields=['campaign', 'status']),
            models.Index(fields=['score']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
        unique_together = [['campaign', 'company']]
    
    def __str__(self):
        return f"{self.company.name} - Score: {self.score} ({self.status})"
    
    @property
    def primary_contact(self):
        """Get the primary decision maker contact"""
        return self.company.contacts.filter(is_decision_maker=True).first()
    
    def calculate_total_score(self):
        """
        Calculate total score based on components and confidence multiplier.
        """
        base_score = self.problem_fit + self.company_fit + self.decision_maker_fit + self.timing_fit
        final_score = int(base_score * self.confidence_multiplier)
        self.score = min(final_score, 20)  # Cap at 20
        return self.score
    
    def approve(self):
        """Approve lead for CRM sync"""
        self.status = 'approved'
        self.save()
    
    def reject(self, reason=''):
        """Reject lead"""
        self.status = 'rejected'
        self.save()
    
    def sync_to_zoho(self, zoho_lead_id):
        """Mark lead as synced to Zoho"""
        self.zoho_lead_id = zoho_lead_id
        self.crm_lead_id = zoho_lead_id
        self.status = 'zoho_synced'
        self.save()

    def sync_to_hubspot(self, hubspot_contact_id):
        """Mark lead as synced to HubSpot"""
        self.hubspot_contact_id = hubspot_contact_id
        self.crm_lead_id = hubspot_contact_id
        self.status = 'hubspot_synced'
        self.save()
    
    def meets_minimum_score(self, minimum_score):
        """Check if lead meets minimum score threshold"""
        return self.score >= minimum_score


class LeadFeedback(models.Model):
    """
    Lead feedback captures sales outcomes for machine learning.
    This enables the feedback loop to improve scoring over time.
    """
    
    OUTCOME_CHOICES = [
        ('qualified', 'Qualified'),
        ('proposal', 'Proposal Sent'),
        ('won', 'Won'),
        ('lost', 'Lost'),
        ('disqualified', 'Disqualified'),
    ]
    
    lead = models.OneToOneField(
        Lead,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    
    outcome = models.CharField(max_length=50, choices=OUTCOME_CHOICES)
    deal_value = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Deal value if won"
    )
    deal_currency = models.CharField(max_length=3, default='NGN')
    
    # Feedback details
    reasons = models.TextField(blank=True, help_text="Reasons for outcome")
    actual_solution = models.CharField(max_length=255, blank=True, help_text="Solution actually purchased")
    sales_cycle_days = models.IntegerField(null=True, blank=True, help_text="Length of sales cycle in days")
    
    # Predictive data
    predicted_conversion = models.FloatField(null=True, blank=True, help_text="Model's predicted conversion probability")
    actual_conversion = models.FloatField(default=1.0 if outcome == 'won' else 0.0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['lead']),
            models.Index(fields=['outcome']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.lead.company.name} - {self.outcome}"
