from django.db import models
from apps.companies.models import Company


class Contact(models.Model):
    """
    Contact stores public professional contact information.
    Distinguished from decision-makers - a company can have many contacts.
    """
    
    SOURCE_CHOICES = [
        ('website', 'Website'),
        ('linkedin', 'LinkedIn'),
        ('manual', 'Manual Entry'),
        ('enrichment', 'Data Enrichment'),
        ('other', 'Other'),
    ]
    
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='contacts'
    )
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    
    job_title = models.CharField(max_length=200)
    
    # Contact information
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=255, blank=True)
    
    # Social profiles
    linkedin_url = models.URLField(max_length=2000, blank=True)
    
    # Source and verification
    source = models.CharField(max_length=100, choices=SOURCE_CHOICES, default='manual')
    verified = models.BooleanField(default=False)
    
    # Decision maker flag
    is_decision_maker = models.BooleanField(default=False, help_text="Whether this contact is a decision maker")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company']),
            models.Index(fields=['email']),
            models.Index(fields=['job_title']),
            models.Index(fields=['is_decision_maker']),
        ]
    
    def __str__(self):
        full_name = f"{self.first_name} {self.last_name}".strip()
        return f"{full_name} - {self.job_title} at {self.company.name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def is_target_role(self, target_roles=None):
        """
        Check if this contact's job title matches target roles.
        """
        if not target_roles:
            return False
        
        job_title_lower = self.job_title.lower()
        return any(role.lower() in job_title_lower for role in target_roles)
