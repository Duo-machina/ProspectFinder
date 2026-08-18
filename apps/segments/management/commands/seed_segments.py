"""Management command to seed target segments from the service definitions."""
from django.core.management.base import BaseCommand
from apps.segments.models import TargetSegment


class Command(BaseCommand):
    help = "Seed TargetSegment rows from services/target_segments.py (idempotent)."

    def handle(self, *args, **options):
        created, updated = TargetSegment.load_from_services()
        self.stdout.write(self.style.SUCCESS(
            f"Done. Segments synced: {created} created, {updated} updated."
        ))