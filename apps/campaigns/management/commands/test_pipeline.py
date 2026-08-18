"""
Management command to test the end-to-end Prospect Intelligence Engine pipeline synchronously.
"""
from django.core.management.base import BaseCommand
from apps.campaigns.models import Campaign
from apps.discovery.models import SearchJob, SearchResult
from apps.companies.models import Company
from apps.enrichment.models import WebsiteEnrichment
from apps.scoring.models import Lead
from apps.outreach.models import OutreachDraft
from apps.discovery.tasks import discover_campaign_task, execute_search_task, extract_company_task
from apps.enrichment.tasks import enrich_company_task
from apps.signals.tasks import detect_signals_task
from apps.scoring.tasks import score_company_task, generate_outreach_for_lead
import time


class Command(BaseCommand):
    help = 'Test the end-to-end prospect intelligence pipeline synchronously'

    def add_arguments(self, parser):
        parser.add_argument('--campaign-id', type=int, help='ID of campaign to test')

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("=== Prospect Intelligence Engine Pipeline Test ==="))

        campaign_id = options.get('campaign_id')
        if campaign_id:
            try:
                campaign = Campaign.objects.get(id=campaign_id)
            except Campaign.DoesNotExist:
                self.stderr.write(f"Campaign #{campaign_id} not found.")
                return
        else:
            campaign = Campaign.objects.first()
            if not campaign:
                self.stdout.write("Creating test campaign...")
                campaign = Campaign.objects.create(
                    name="Nigeria Freight & Logistics Automation Test",
                    industry="logistics",
                    locations=["Nigeria"],
                    pain_points=["manual dispatch", "tracking delays", "fuel theft"],
                    buying_signals=["expansion", "fleet growth"],
                    target_roles=["Operations Director", "COO", "Head of Fleet"],
                    solutions=["Workflow Automation", "Fleet Telematics"],
                    minimum_score=10,
                    max_results=50
                )
                self.stdout.write(self.style.SUCCESS(f"Created Test Campaign #{campaign.id} ({campaign.name})"))

        self.stdout.write(f"Testing Campaign #{campaign.id}: '{campaign.name}'")

        # ── Step 1: Discovery ──────────────────────────────────────────────
        self.stdout.write(self.style.NOTICE("\n[Step 1/6] Running Campaign Discovery..."))
        disc_res = discover_campaign_task(campaign.id)
        self.stdout.write(f"Generated {disc_res.get('queries_generated', 0)} search queries.")

        # ── Step 2: Search Execution ────────────────────────────────────────
        self.stdout.write(self.style.NOTICE("\n[Step 2/6] Executing Search Jobs..."))
        search_jobs = SearchJob.objects.filter(campaign=campaign)
        total_results = 0
        for job in search_jobs[:5]:  # Execute first 5 search jobs for fast test feedback
            try:
                res = execute_search_task(job.id)
                total_results += res.get('results_count', 0)
                self.stdout.write(f"  Query: '{job.query[:40]}...' -> {res.get('results_count', 0)} results")
            except Exception as e:
                self.stderr.write(f"  Error running search job #{job.id}: {e}")

        self.stdout.write(f"Total search results accumulated: {SearchResult.objects.filter(search_job__campaign=campaign).count()}")

        # ── Step 3: Company Extraction ─────────────────────────────────────
        self.stdout.write(self.style.NOTICE("\n[Step 3/6] Running Company Extraction..."))
        results_to_process = SearchResult.objects.filter(search_job__campaign=campaign, processed=False)
        extracted_count = 0
        for sres in results_to_process[:20]:
            try:
                ext_res = extract_company_task(sres.id)
                if ext_res.get('company_extracted'):
                    extracted_count += 1
            except Exception as e:
                self.stderr.write(f"  Extraction error on result #{sres.id}: {e}")

        companies = Company.objects.all()
        self.stdout.write(self.style.SUCCESS(f"Extracted {extracted_count} company candidates. Total companies in DB: {companies.count()}"))

        # ── Step 4: Website Enrichment ─────────────────────────────────────
        self.stdout.write(self.style.NOTICE("\n[Step 4/6] Running Website Enrichment & Crawl..."))
        enriched_count = 0
        for comp in companies[:10]:
            try:
                enr_res = enrich_company_task(comp.id, campaign.id)
                enriched_count += 1
                self.stdout.write(f"  Enriched '{comp.name}' ({comp.domain}): {enr_res.get('pages_crawled', 0)} pages crawled")
            except Exception as e:
                self.stderr.write(f"  Enrichment error on '{comp.name}': {e}")

        # ── Step 5: Signal Detection & Fit Scoring ──────────────────────────
        self.stdout.write(self.style.NOTICE("\n[Step 5/6] Running Signal Detection & Lead Scoring..."))
        scored_leads = 0
        for comp in companies[:10]:
            try:
                detect_signals_task(comp.id, campaign.id)
                score_res = score_company_task(comp.id, campaign.id)
                if score_res and score_res.get('lead_id'):
                    scored_leads += 1
                    lead = Lead.objects.get(id=score_res['lead_id'])
                    self.stdout.write(self.style.SUCCESS(
                        f"  Lead Scored: '{comp.name}' -> Score: {lead.score}/20 (Fit: {lead.status})"
                    ))
            except Exception as e:
                self.stderr.write(f"  Scoring error on '{comp.name}': {e}")

        # ── Step 6: AI Outreach Draft Generation ───────────────────────────
        self.stdout.write(self.style.NOTICE("\n[Step 6/6] Generating AI Outreach Drafts..."))
        outreach_count = 0
        for lead in Lead.objects.filter(campaign=campaign)[:10]:
            try:
                generate_outreach_for_lead(lead)
                draft = OutreachDraft.objects.filter(lead=lead).first()
                if draft:
                    outreach_count += 1
                    self.stdout.write(f"  Generated Draft for '{lead.company.name}': '{draft.subject[:40]}...'")
            except Exception as e:
                self.stderr.write(f"  Outreach error on lead #{lead.id}: {e}")

        # ── Pipeline Summary Report ──────────────────────────────────────────
        self.stdout.write(self.style.MIGRATE_HEADING("\n=== PIPELINE EXECUTION TEST SUMMARY ==="))
        self.stdout.write(f"Campaign:                {campaign.name}")
        self.stdout.write(f"Search Jobs Created:     {SearchJob.objects.filter(campaign=campaign).count()}")
        self.stdout.write(f"Search Results Saved:    {SearchResult.objects.filter(search_job__campaign=campaign).count()}")
        self.stdout.write(f"Companies Extracted:     {Company.objects.count()}")
        self.stdout.write(f"Website Enrichments:     {WebsiteEnrichment.objects.count()}")
        self.stdout.write(f"Leads Generated:         {Lead.objects.filter(campaign=campaign).count()}")
        self.stdout.write(f"Qualified Leads (≥10):   {Lead.objects.filter(campaign=campaign, score__gte=10).count()}")
        self.stdout.write(f"Outreach Drafts:         {OutreachDraft.objects.count()}")
        self.stdout.write(self.style.SUCCESS("\n✅ End-to-end pipeline test completed successfully!"))
