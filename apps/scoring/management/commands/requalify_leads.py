"""
Management command to re-qualify existing leads after qualification rules change.

Re-scores all leads (or a single campaign's leads) using the current gates and
bulk-rejects clearly-junk records (vendors, publishers, out-of-geography, or
non-operating companies) so the dashboard reflects only actionable prospects.

Usage:
    python manage.py requalify_leads
    python manage.py requalify_leads --campaign-id 3
    python manage.py requalify_leads --dry-run
"""
from django.core.management.base import BaseCommand

from apps.campaigns.models import Campaign
from apps.companies.models import Company
from apps.scoring.models import Lead
from apps.scoring.tasks import (
    _is_actionable_prospect,
    _looks_like_operating_company,
    _sells_the_solution,
    score_company_task,
)
from services.lead_scorer import LeadScorer


class Command(BaseCommand):
    help = 'Re-qualify existing leads using the current scoring and qualification gates'

    def add_arguments(self, parser):
        parser.add_argument('--campaign-id', type=int, help='Only re-qualify leads for this campaign')
        parser.add_argument('--dry-run', action='store_true', help='Report what would change without saving')

    def handle(self, *args, **options):
        campaign_id = options.get('campaign_id')
        dry_run = options.get('dry_run')

        leads_qs = Lead.objects.select_related('company', 'campaign', 'primary_contact')
        if campaign_id:
            leads_qs = leads_qs.filter(campaign_id=campaign_id)

        total = leads_qs.count()
        self.stdout.write(f"Re-qualifying {total} leads{' (dry run)' if dry_run else ''}...")

        scorer = LeadScorer()
        stats = {'qualified': 0, 'scored': 0, 'rejected': 0, 'unchanged': 0, 'errors': 0}

        for lead in leads_qs:
            company = lead.company
            campaign = lead.campaign
            evidence_list = list(company.evidence.all())

            try:
                scoring_result = scorer.calculate_lead_score(company, campaign, evidence_list)
                primary_contact = company.get_primary_contact()
                actionable = _is_actionable_prospect(
                    company, campaign, scoring_result, evidence_list, primary_contact
                )

                new_status = 'qualified' if actionable else 'scored'
                # Explicitly reject junk records rather than leaving them as scored.
                if not _looks_like_operating_company(company) or _sells_the_solution(company):
                    new_status = 'rejected'

                if lead.status == new_status:
                    stats['unchanged'] += 1
                    continue

                if dry_run:
                    self.stdout.write(
                        f"  [dry-run] {company.name} ({company.domain}): "
                        f"{lead.status} -> {new_status} (score={scoring_result['total_score']})"
                    )
                else:
                    lead.status = new_status
                    lead.score = scoring_result['total_score']
                    lead.problem_fit = scoring_result['problem_fit']
                    lead.company_fit = scoring_result['company_fit']
                    lead.decision_maker_fit = scoring_result['decision_maker_fit']
                    lead.timing_fit = scoring_result['timing_fit']
                    lead.confidence_multiplier = scoring_result['confidence_multiplier']
                    lead.save()
                    if lead.status == 'qualified' and not lead.outreach_drafts.exists():
                        try:
                            from apps.scoring.tasks import generate_outreach_for_lead
                            generate_outreach_for_lead(lead)
                        except Exception:
                            pass
                    self.stdout.write(
                        f"  {company.name} ({company.domain}): {lead.status} -> {new_status} "
                        f"(score={lead.score})"
                    )

                stats[new_status] = stats.get(new_status, 0) + 1
            except Exception as e:
                stats['errors'] += 1
                self.stderr.write(f"  Error on lead #{lead.id} ({company.name}): {e}")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. Qualified: {stats['qualified']}, Scored: {stats['scored']}, "
            f"Rejected: {stats['rejected']}, Unchanged: {stats['unchanged']}, Errors: {stats['errors']}"
        ))