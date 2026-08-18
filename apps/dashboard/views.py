"""
Dashboard views — Prospect Intelligence Engine.

Serves the run dashboard and aggregated pipeline stats
covering the full end-to-end orchestration workflow:
  Discovery → Extraction → Enrichment → Signals → Scoring
  → Lead Review → Outreach → Zoho CRM Sync
"""
import json
import logging
from datetime import timedelta
from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.views.decorators.http import require_http_methods
from django.db.models import Count, Avg, Sum, Q, Max, F
from django.utils import timezone

logger = logging.getLogger(__name__)


class DashboardView(View):
    """Render the main run dashboard HTML page."""

    def get(self, request):
        return render(request, 'dashboard/index.html')


@require_http_methods(["GET"])
def pipeline_stats(request):
    """
    Comprehensive pipeline stats for the overview dashboard.
    Returns counts and metrics across every stage of the pipeline.
    """
    from apps.campaigns.models import Campaign
    from apps.companies.models import Company
    from apps.discovery.models import SearchJob, SearchResult
    from apps.enrichment.models import WebsiteEnrichment
    from apps.scoring.models import Lead
    from apps.outreach.models import OutreachDraft

    seven_days_ago = timezone.now() - timedelta(days=7)

    # ── Campaign stats ─────────────────────────────────────────────
    campaign_qs = Campaign.objects.aggregate(
        total=Count('id'),
        draft=Count('id', filter=Q(status='draft')),
        running=Count('id', filter=Q(status='running')),
        completed=Count('id', filter=Q(status='completed')),
        paused=Count('id', filter=Q(status='paused')),
    )

    # ── Discovery stats ────────────────────────────────────────────
    search_stats = SearchJob.objects.aggregate(
        total_jobs=Count('id'),
        completed_jobs=Count('id', filter=Q(status='completed')),
        failed_jobs=Count('id', filter=Q(status='failed')),
        running_jobs=Count('id', filter=Q(status='running')),
        total_results=Sum('results_count'),
    )

    search_results_total = SearchResult.objects.count()
    search_results_processed = SearchResult.objects.filter(processed=True).count()

    # ── Company stats ──────────────────────────────────────────────
    company_stats = Company.objects.aggregate(
        total=Count('id'),
        verified=Count('id', filter=Q(website_verified=True)),
        enriched=Count('id', filter=Q(last_enriched_at__isnull=False)),
        recent=Count('id', filter=Q(created_at__gte=seven_days_ago)),
    )

    # ── Enrichment stats ───────────────────────────────────────────
    enrichment_stats = WebsiteEnrichment.objects.aggregate(
        total=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
        failed=Count('id', filter=Q(status='failed')),
        pending=Count('id', filter=Q(status='pending')),
        crawling=Count('id', filter=Q(status='crawling')),
    )

    # ── Lead stats ─────────────────────────────────────────────────
    lead_stats = Lead.objects.aggregate(
        total=Count('id'),
        new=Count('id', filter=Q(status='new')),
        scored=Count('id', filter=Q(status='scored')),
        qualified=Count('id', filter=Q(status='qualified')),
        approved=Count('id', filter=Q(status='approved')),
        rejected=Count('id', filter=Q(status='rejected')),
        zoho_synced=Count('id', filter=Q(status='zoho_synced')),
        high_quality=Count('id', filter=Q(status__in=['qualified', 'approved', 'zoho_synced', 'opportunity'], score__gte=15)),
        avg_score=Avg('score'),
        opportunity_score_avg=Avg('company__opportunity_score'),
        opportunity_score_high=Count('id', filter=Q(company__opportunity_score__gte=70)),
        recent=Count('id', filter=Q(created_at__gte=seven_days_ago)),
    )
    # Apply the same operating-company gate used by scoring to existing records;
    # this keeps the headline metric accurate before a background requalification
    # task has finished.
    from apps.scoring.tasks import _looks_like_operating_company
    visible_qualified = [
        lead for lead in Lead.objects.filter(status='qualified').select_related(
            'company', 'campaign', 'primary_contact'
        )
        if _looks_like_operating_company(lead.company)
        and lead.score >= lead.campaign.minimum_score
        and (
            lead.company.email or lead.company.phone
            or (lead.primary_contact and (
                lead.primary_contact.email
                or lead.primary_contact.phone
                or lead.primary_contact.linkedin_url
            ))
        )
    ]
    lead_stats['qualified'] = len(visible_qualified)
    visible_lead_ids = [lead.id for lead in Lead.objects.filter(
        status__in=['qualified', 'approved', 'zoho_synced', 'opportunity']
    ).select_related('company', 'campaign', 'primary_contact') if _looks_like_operating_company(lead.company)]

    # ── Segment distribution (across qualified+ leads) ─────────────
    segment_distribution = dict(
        Lead.objects.filter(
            status__in=['qualified', 'approved', 'zoho_synced', 'opportunity']
        ).filter(
            company__segment__isnull=False
        ).values('company__segment__name').annotate(
            count=Count('id')
        ).values_list('company__segment__name', 'count')
    )

    # ── Outreach stats ─────────────────────────────────────────────
    outreach_stats = OutreachDraft.objects.aggregate(
        total=Count('id', filter=Q(lead_id__in=visible_lead_ids)),
        draft=Count('id', filter=Q(status='draft', lead_id__in=visible_lead_ids)),
        approved=Count('id', filter=Q(status='approved', lead_id__in=visible_lead_ids)),
        sent=Count('id', filter=Q(status='sent', lead_id__in=visible_lead_ids)),
    )

    # ── Pipeline throughput (counts per stage) ─────────────────────
    pipeline = {
        'discovery':  search_results_total,
        'extracted':  search_results_processed,
        'companies':  company_stats['total'] or 0,
        'enriched':   enrichment_stats['completed'] or 0,
        'leads':      lead_stats['total'] or 0,
        'scored':     lead_stats['scored'] or 0,
        'approved':   lead_stats['approved'] or 0,
        'synced':     lead_stats['zoho_synced'] or 0,
        'outreach':   outreach_stats['sent'] or 0,
    }

    return JsonResponse({
        'campaigns': campaign_qs,
        'search': {
            **search_stats,
            'total_results': search_stats.get('total_results') or 0,
            'results_total': search_results_total,
            'results_processed': search_results_processed,
        },
        'companies': company_stats,
        'enrichment': enrichment_stats,
        'leads': {
            **lead_stats,
            'avg_score': round(lead_stats['avg_score'] or 0, 1),
            'opportunity_score_avg': round(lead_stats['opportunity_score_avg'] or 0, 1),
            'opportunity_score_high': lead_stats['opportunity_score_high'] or 0,
            'segment_distribution': segment_distribution,
        },
        'outreach': outreach_stats,
        'pipeline': pipeline,
    })


@require_http_methods(["GET"])
def campaign_progress(request, campaign_id):
    """
    Returns the real-time progress of a specific campaign across the pipeline.
    """
    from apps.campaigns.models import Campaign
    from apps.discovery.models import SearchJob, SearchResult
    from apps.scoring.models import Lead
    
    try:
        campaign = Campaign.objects.get(id=campaign_id)
    except Campaign.DoesNotExist:
        return JsonResponse({'error': 'Campaign not found'}, status=404)

    # 1. Discovery Progress
    jobs = SearchJob.objects.filter(campaign=campaign)
    total_jobs = jobs.count()
    completed_jobs = jobs.filter(status='completed').count()
    discovery_pct = (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0

    # 2. Extraction Progress
    results = SearchResult.objects.filter(search_job__campaign=campaign)
    total_results = results.count()
    processed_results = results.filter(processed=True).count()
    extraction_pct = (processed_results / total_results * 100) if total_results > 0 else 0

    # 3. Enrichment Progress
    # WebsiteEnrichment intentionally belongs to a company, not a campaign. The
    # campaign's counter is therefore the reliable denominator here; attempting
    # ``enrichments__campaign`` queried a relation that does not exist and caused
    # this endpoint's 500 error.
    scored_companies = Lead.objects.filter(campaign=campaign).values('company_id').distinct().count()
    # Re-runs can reuse an existing company record and therefore do not increase
    # total_companies_found. Keep historic campaigns meaningful as well.
    total_companies = max(campaign.total_companies_found, scored_companies)
    enrichment_pct = (scored_companies / total_companies * 100) if total_companies else 0

    # 4. Scoring Progress
    total_leads = Lead.objects.filter(campaign=campaign).count()
    # Leads are now intentionally created only for actionable prospects. The
    # campaign counter captures all extracted companies, while this count shows
    # how many passed qualification.
    scoring_pct = (scored_companies / total_companies * 100) if total_companies else 0

    return JsonResponse({
        'campaign_name': campaign.name,
        'status': campaign.status,
        'progress': {
            'discovery': round(discovery_pct, 1),
            'extraction': round(extraction_pct, 1),
            'enrichment': round(enrichment_pct, 1),
            'signals': round(enrichment_pct, 1),
            'segment': round(enrichment_pct, 1),
            'scoring': round(scoring_pct, 1),
        },
        'counts': {
            'total_results': total_results,
            'total_companies': total_companies,
            'total_leads': total_leads
        }
    })


@require_http_methods(["GET"])
def campaign_pipeline_status(request, campaign_id):
    """
    Per-campaign pipeline breakdown — used by the stage tracker in the UI.
    """
    from apps.campaigns.models import Campaign
    from apps.discovery.models import SearchJob, SearchResult
    from apps.scoring.models import Lead
    from apps.outreach.models import OutreachDraft

    try:
        campaign = Campaign.objects.get(id=campaign_id)
    except Campaign.DoesNotExist:
        return JsonResponse({'error': 'Campaign not found'}, status=404)

    search_jobs = SearchJob.objects.filter(campaign=campaign)
    search_result_ids = SearchResult.objects.filter(
        search_job__campaign=campaign
    ).values_list('id', flat=True)

    leads = Lead.objects.filter(campaign=campaign)
    outreach = OutreachDraft.objects.filter(lead__campaign=campaign)

    return JsonResponse({
        'campaign': {
            'id': campaign.id,
            'name': campaign.name,
            'status': campaign.status,
            'industry': campaign.industry,
            'started_at': campaign.started_at.isoformat() if campaign.started_at else None,
            'completed_at': campaign.completed_at.isoformat() if campaign.completed_at else None,
            'total_companies_found': campaign.total_companies_found,
            'total_leads_generated': campaign.total_leads_generated,
            'total_leads_approved': campaign.total_leads_approved,
        },
        'search': {
            'total_jobs': search_jobs.count(),
            'completed': search_jobs.filter(status='completed').count(),
            'running': search_jobs.filter(status='running').count(),
            'failed': search_jobs.filter(status='failed').count(),
            'total_results': search_jobs.aggregate(t=Sum('results_count'))['t'] or 0,
        },
        'leads': {
            'total': leads.count(),
            'new': leads.filter(status='new').count(),
            'scored': leads.filter(status='scored').count(),
            'qualified': leads.filter(status='qualified').count(),
            'approved': leads.filter(status='approved').count(),
            'rejected': leads.filter(status='rejected').count(),
            'zoho_synced': leads.filter(status='zoho_synced').count(),
            'high_quality': leads.filter(score__gte=15).count(),
            'avg_score': round(leads.aggregate(a=Avg('score'))['a'] or 0, 1),
            'opportunity_score_avg': round(leads.aggregate(a=Avg('company__opportunity_score'))['a'] or 0, 1),
            'opportunity_score_high': leads.filter(company__opportunity_score__gte=70).count(),
            'segment_distribution': dict(
                leads.filter(company__segment__isnull=False)
                .values('company__segment__name')
                .annotate(count=Count('id'))
                .values_list('company__segment__name', 'count')
            ),
        },
        'outreach': {
            'total': outreach.count(),
            'draft': outreach.filter(status='draft').count(),
            'approved': outreach.filter(status='approved').count(),
            'sent': outreach.filter(status='sent').count(),
        },
    })


@require_http_methods(["GET"])
def recent_leads(request):
    """
    Latest 20 leads across all campaigns — for the live feed panel.
    """
    from apps.scoring.models import Lead
    from apps.scoring.tasks import _looks_like_operating_company

    limit = int(request.GET.get('limit', 20))
    campaign_id = request.GET.get('campaign_id')

    base_qs = Lead.objects.select_related('company', 'company__segment', 'campaign', 'primary_contact')
    if campaign_id:
        base_qs = base_qs.filter(campaign_id=campaign_id)

    def serialize_lead(lead):
        has_contact = bool(
            lead.company.email or lead.company.phone
            or (lead.primary_contact and (
                lead.primary_contact.email or lead.primary_contact.phone or lead.primary_contact.linkedin_url
            ))
        )
        evidence_count = lead.company.evidence.count()
        reasons = []
        opp_score = lead.company.opportunity_score or 0
        from apps.scoring.tasks import _looks_like_operating_company, _sells_the_solution
        if not _looks_like_operating_company(lead.company):
            reasons.append('non-operating company, publisher, or institutional portal')
        elif _sells_the_solution(lead.company):
            reasons.append('software vendor, consultancy, or solution seller')
        elif lead.score < lead.campaign.minimum_score and opp_score < 45:
            reasons.append(f"score below minimum (Lead: {lead.campaign.minimum_score}, Opp: 45)")
        if not has_contact:
            reasons.append('no public email, phone or LinkedIn contact route')
        if evidence_count == 0:
            reasons.append('no buying signal evidence')
        return {
            'id': lead.id,
            'company': lead.company.name,
            'company_domain': lead.company.domain or '',
            'company_industry': lead.company.industry or '',
            'company_country': lead.company.country or '',
            'segment_key': lead.company.segment.key if lead.company.segment else None,
            'segment_name': lead.company.segment.name if lead.company.segment else None,
            'segment_priority': lead.company.segment.priority if lead.company.segment else '',
            'opportunity_score': lead.company.opportunity_score,
            'scoring_breakdown': lead.company.scoring_breakdown or {},
            'campaign': lead.campaign.name,
            'campaign_id': lead.campaign_id,
            'score': lead.score,
            'problem_fit': lead.problem_fit,
            'company_fit': lead.company_fit,
            'decision_maker_fit': lead.decision_maker_fit,
            'timing_fit': lead.timing_fit,
            'confidence_multiplier': lead.confidence_multiplier,
            'status': lead.status,
            'identified_problem': lead.identified_problem,
            'recommended_solution': lead.recommended_solution,
            'outreach_angle': lead.outreach_angle,
            'zoho_lead_id': lead.zoho_lead_id,
            'contact_name': lead.primary_contact.full_name if lead.primary_contact else None,
            'contact_title': lead.primary_contact.job_title if lead.primary_contact else None,
            'contact_email': (
                lead.primary_contact.email if lead.primary_contact and lead.primary_contact.email else lead.company.email
            ),
            'contact_phone': (
                lead.primary_contact.phone if lead.primary_contact and lead.primary_contact.phone else lead.company.phone
            ),
            'contact_linkedin': (
                lead.primary_contact.linkedin_url if lead.primary_contact else ''
            ),
            'evidence_count': evidence_count,
            'qualification_reasons': reasons,
            'created_at': lead.created_at.isoformat(),
        }

    scored_qs = base_qs.filter(
        status__in=['scored', 'qualified', 'approved', 'zoho_synced', 'opportunity']
    ).order_by('-score', '-created_at')
    queue_qs = base_qs.filter(
        status__in=['qualified', 'approved', 'zoho_synced', 'opportunity']
    ).filter(
        Q(score__gte=F('campaign__minimum_score')) | Q(company__opportunity_score__gte=45)
    ).filter(
        Q(company__email__gt='') | Q(company__phone__gt='')
        | Q(primary_contact__email__gt='') | Q(primary_contact__phone__gt='')
        | Q(primary_contact__linkedin_url__gt='')
    ).order_by('-score', '-created_at')

    scored_leads = [serialize_lead(lead) for lead in scored_qs[:limit]]
    leads = [
        serialize_lead(lead) for lead in queue_qs[:limit]
        if _looks_like_operating_company(lead.company)
    ]

    return JsonResponse({
        'leads': leads,
        'scored_leads': scored_leads,
        'total': len(leads),
        'scored_total': len(scored_leads),
    })


@require_http_methods(["POST"])
def requalify_leads(request):
    """
    Re-qualify existing leads using the current scoring and qualification gates.
    Rejects vendors/publishers/out-of-geography records and re-scores the rest.
    Returns a summary of status changes.
    """
    from apps.scoring.models import Lead
    from apps.scoring.tasks import (
        _is_actionable_prospect,
        _looks_like_operating_company,
        _sells_the_solution,
    )
    from services.lead_scorer import LeadScorer

    campaign_id = request.GET.get('campaign_id') or request.POST.get('campaign_id')
    leads_qs = Lead.objects.select_related('company', 'campaign', 'primary_contact')
    if campaign_id:
        leads_qs = leads_qs.filter(campaign_id=campaign_id)

    scorer = LeadScorer()
    stats = {'qualified': 0, 'scored': 0, 'rejected': 0, 'unchanged': 0, 'errors': 0}
    changed = []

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
            if not _looks_like_operating_company(company) or _sells_the_solution(company):
                new_status = 'rejected'

            if lead.status == new_status:
                stats['unchanged'] += 1
                continue

            lead.status = new_status
            lead.score = scoring_result['total_score']
            lead.problem_fit = scoring_result['problem_fit']
            lead.company_fit = scoring_result['company_fit']
            lead.decision_maker_fit = scoring_result['decision_maker_fit']
            lead.timing_fit = scoring_result['timing_fit']
            lead.confidence_multiplier = scoring_result['confidence_multiplier']
            lead.save()
            stats[new_status] = stats.get(new_status, 0) + 1
            changed.append({
                'company': company.name,
                'domain': company.domain or '',
                'from': lead.status,
                'to': new_status,
                'score': lead.score,
            })
        except Exception as e:
            stats['errors'] += 1
            logger.error(f"Requalify error on lead #{lead.id} ({company.name}): {e}")

    return JsonResponse({'stats': stats, 'changed': changed})


@require_http_methods(["GET"])
def search_job_list(request):
    """
    Recent search jobs — for the discovery monitor panel.
    """
    from apps.discovery.models import SearchJob

    campaign_id = request.GET.get('campaign_id')
    limit = int(request.GET.get('limit', 30))

    qs = SearchJob.objects.select_related('campaign').order_by('-created_at')
    if campaign_id:
        qs = qs.filter(campaign_id=campaign_id)

    jobs = []
    for job in qs[:limit]:
        jobs.append({
            'id': job.id,
            'campaign': job.campaign.name,
            'campaign_id': job.campaign_id,
            'query': job.query,
            'provider': job.provider,
            'status': job.status,
            'results_count': job.results_count,
            'error_message': job.error_message,
            'started_at': job.started_at.isoformat() if job.started_at else None,
            'completed_at': job.completed_at.isoformat() if job.completed_at else None,
            'duration_seconds': job.duration_seconds,
            'created_at': job.created_at.isoformat(),
        })

    return JsonResponse({'jobs': jobs})


@require_http_methods(["GET"])
def enrichment_list(request):
    """
    Recent enrichment jobs — for the enrichment monitor panel.
    """
    from apps.enrichment.models import WebsiteEnrichment

    limit = int(request.GET.get('limit', 20))
    qs = WebsiteEnrichment.objects.select_related('company').order_by('-created_at')[:limit]

    items = []
    for e in qs:
        items.append({
            'id': e.id,
            'company': e.company.name,
            'company_id': e.company_id,
            'url': e.url,
            'status': e.status,
            'pages_crawled': e.pages_crawled,
            'pages_analyzed': e.pages_analyzed,
            'duration_seconds': e.duration_seconds,
            'error_message': e.error_message,
            'created_at': e.created_at.isoformat(),
        })

    return JsonResponse({'enrichments': items})


@require_http_methods(["GET"])
def outreach_list(request):
    """
    Outreach drafts — for the outreach panel.
    """
    from apps.outreach.models import OutreachDraft

    lead_id = request.GET.get('lead_id')
    campaign_id = request.GET.get('campaign_id')
    limit = int(request.GET.get('limit', 20))

    from apps.scoring.tasks import _looks_like_operating_company
    qs = OutreachDraft.objects.select_related('lead__company', 'lead__campaign').filter(
        lead__status__in=['qualified', 'approved', 'zoho_synced', 'opportunity']
    ).order_by('-created_at')
    if lead_id:
        qs = qs.filter(lead_id=lead_id)
    if campaign_id:
        qs = qs.filter(lead__campaign_id=campaign_id)

    items = []
    for d in qs[:limit]:
        if not _looks_like_operating_company(d.lead.company):
            continue
        items.append({
            'id': d.id,
            'lead_id': d.lead_id,
            'company': d.lead.company.name,
            'campaign': d.lead.campaign.name,
            'subject': d.subject,
            'body': d.body,
            'channel': d.channel,
            'status': d.status,
            'ai_generated': d.ai_generated,
            'sent_at': d.sent_at.isoformat() if d.sent_at else None,
            'created_at': d.created_at.isoformat(),
        })

    return JsonResponse({'drafts': items})
