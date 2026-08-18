"""
TargetSegment stores the 5 priority Pluggedspace target client segments.
The source of truth (ICP definitions) lives in services/target_segments.py +
services/segments/*.py; this model persists the segment registry so it can be
referenced by companies, campaigns, scoring and the admin/API.
"""

from django.db import models


class TargetSegment(models.Model):
    """A target client segment derived from the 5-offer ICP definitions."""

    key = models.CharField(max_length=100, unique=True, help_text="Canonical segment key (e.g. logistics_supply_chain)")
    name = models.CharField(max_length=200, help_text="Display name (e.g. Logistics, Supply Chain & Field Operations)")

    # Priority
    priority_rank = models.IntegerField(default=5, help_text="1 = highest priority")
    priority = models.CharField(max_length=32, blank=True, help_text="Priority stars (e.g. ★★★★★)")

    # Full ICP definition (mirrors services/target_segments.py)
    icp = models.JSONField(default=dict, blank=True, help_text="Ideal Customer Profile attributes")
    pain_points = models.JSONField(default=list, blank=True)
    buying_signals = models.JSONField(default=list, blank=True)
    buyers = models.JSONField(default=dict, blank=True, help_text="{'primary': [...], 'secondary': [...]}")
    primary_offers = models.JSONField(default=list, blank=True)
    expansion_offers = models.JSONField(default=list, blank=True)
    weave_potential = models.CharField(max_length=255, blank=True)
    search_queries = models.JSONField(default=list, blank=True)
    industries = models.JSONField(default=list, blank=True, help_text="Industry profile keys that map to this segment")
    description = models.TextField(blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['priority_rank', 'name']
        indexes = [
            models.Index(fields=['key']),
            models.Index(fields=['priority_rank']),
        ]

    def __str__(self):
        return f"{self.name} (rank {self.priority_rank})"

    @classmethod
    def load_from_services(cls):
        """
        Sync the TargetSegment rows from services/target_segments.py.
        Idempotent: upserts by key.
        Returns (created_count, updated_count).
        """
        from services.target_segments import (
            TARGET_SEGMENTS, SEGMENT_TO_INDUSTRIES,
        )

        created = 0
        updated = 0

        for key, seg in TARGET_SEGMENTS.items():
            obj, was_created = cls.objects.update_or_create(
                key=key,
                defaults={
                    "name": seg.get("name", key),
                    "priority_rank": seg.get("priority_rank", 5),
                    "priority": seg.get("priority", ""),
                    "icp": seg.get("icp", {}),
                    "pain_points": seg.get("pain_points", []),
                    "buying_signals": seg.get("buying_signals", []),
                    "buyers": seg.get("buyers", {}),
                    "primary_offers": seg.get("primary_offers", []),
                    "expansion_offers": seg.get("expansion_offers", []),
                    "weave_potential": seg.get("weave_potential", ""),
                    "search_queries": seg.get("search_queries", []),
                    "industries": SEGMENT_TO_INDUSTRIES.get(key, []),
                    "description": seg.get("description", ""),
                },
            )
            if was_created:
                created += 1
            else:
                updated += 1

        return created, updated