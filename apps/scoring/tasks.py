from celery import shared_task
import logging

from apps.campaigns.models import Campaign
from apps.companies.models import Company
from apps.scoring.models import Lead
from apps.outreach.models import OutreachDraft
from services.lead_scorer import LeadScorer
from services.outreach_generator import OutreachGenerator

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def score_company_task(self, company_id, campaign_id=None):
    """Score a company for a campaign and create qualified leads/outreach drafts."""
    try:
        company = Company.objects.get(id=company_id)

        if not campaign_id:
            logger.warning(f"No campaign_id provided for company {company_id}, skipping scoring")
            return {'company_id': company_id, 'scored': False, 'reason': 'missing_campaign_context'}

        campaign = Campaign.objects.get(id=campaign_id)
        evidence_list = list(company.evidence.all())

        scorer = LeadScorer()
        scoring_result = scorer.calculate_lead_score(company, campaign, evidence_list)

        identified_problem = _build_identified_problem(company, campaign, evidence_list)
        recommended_solution = scorer.recommend_solution(company, scoring_result)
        outreach_angle = _build_outreach_angle(recommended_solution, identified_problem)

        primary_contact = company.get_primary_contact()
        actionable = _is_actionable_prospect(
            company, campaign, scoring_result, evidence_list, primary_contact
        )
        if not actionable:
            logger.info(
                "Company %s scored as a research candidate for campaign %s "
                "(score=%s, contactable=%s)",
                company.name,
                campaign.name,
                scoring_result['total_score'],
                bool(company.email or (primary_contact and primary_contact.email)),
            )

        existing_lead = Lead.objects.filter(campaign=campaign, company=company).first()
        lead_status = ('qualified' if actionable else 'scored')
        # Preserve downstream human/CRM states, but allow a previously qualified
        # record to be downgraded when the stricter content gate rejects it.
        if existing_lead and existing_lead.status not in ('scored', 'qualified', 'approved', 'rejected'):
            lead_status = existing_lead.status

        lead_data = {
            'primary_contact': primary_contact,
            'score': scoring_result['total_score'],
            'problem_fit': scoring_result['problem_fit'],
            'company_fit': scoring_result['company_fit'],
            'decision_maker_fit': scoring_result['decision_maker_fit'],
            'timing_fit': scoring_result['timing_fit'],
            'confidence_multiplier': scoring_result['confidence_multiplier'],
            'identified_problem': identified_problem,
            'recommended_solution': recommended_solution,
            'outreach_angle': outreach_angle,
            'status': lead_status,
        }

        lead, created = Lead.objects.update_or_create(
            campaign=campaign,
            company=company,
            defaults=lead_data
        )

        if created:
            campaign.total_leads_generated += 1
            campaign.save()

        if lead.status == 'qualified' and not lead.outreach_drafts.exists():
            generate_outreach_for_lead(lead)

        logger.info(f"Lead scoring completed for company {company.name} in campaign {campaign.name}: score={lead.score}")
        return {
            'company_id': company_id,
            'campaign_id': campaign_id,
            'lead_id': lead.id,
            'score': lead.score,
            'status': lead.status,
            'lead_created': True,
            'created': created
        }

    except Company.DoesNotExist:
        logger.error(f"Company {company_id} not found")
        raise
    except Campaign.DoesNotExist:
        logger.error(f"Campaign {campaign_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in score_company_task: {str(e)}")
        raise self.retry(exc=e, countdown=60)


def _build_identified_problem(company: Company, campaign: Campaign, evidence_list: list) -> str:
    """Build a company-specific problem statement.

    The historical logic reused campaign-level pain points for every company,
    which made unrelated prospects look identical. Prefer company-specific
    structured data (business description, services, products) first, then the
    strongest company-specific evidence description (AI audit findings or
    concrete evidence); use campaign pain points only as a last resort.
    """
    evidence_list = list(evidence_list or [])

    # 1) Company-specific structured data is the strongest signal.
    structured = company.structured_data.order_by('-last_analyzed_at').first()
    if structured:
        parts = []
        if structured.business_description:
            parts.append(structured.business_description.strip())
        if structured.services_offered:
            parts.append("Services: " + ', '.join(structured.services_offered[:5]))
        if structured.products_offered:
            parts.append("Products: " + ', '.join(structured.products_offered[:5]))
        if structured.open_positions:
            parts.append("Open roles: " + ', '.join(structured.open_positions[:5]))
        if parts:
            return ' '.join(parts)[:700]

    # 2) Company-specific evidence descriptions (AI audit findings first, then
    # concrete evidence). These describe the company's actual operations.
    preferred = None
    for evidence in evidence_list:
        description = (getattr(evidence, 'description', '') or '').strip()
        if not description:
            continue
        if getattr(evidence, 'evidence_type', '').lower() == 'audit_finding':
            preferred = evidence
            break
        if preferred is None:
            preferred = evidence

    if preferred:
        details = (getattr(preferred, 'description', '') or '').strip()
        if details:
            cleaned = ' '.join(details.split())
            cleaned = cleaned.replace('Observed Bottlenecks:', 'Observed bottlenecks:')
            cleaned = cleaned.replace('Hypothesized Leakage:', 'Hypothesized leakage:')
            cleaned = cleaned.replace('Evidence:', 'Evidence:')
            return cleaned[:700]

    # 3) Fall back to campaign pain points.
    if campaign.pain_points:
        return ' / '.join(campaign.pain_points[:2])

    return 'Potential operational efficiency or automation opportunity'


def _is_actionable_prospect(company, campaign, scoring_result, evidence_list, primary_contact) -> bool:
    """Only create Leads that sales can reasonably contact and act on.

    Qualifies a prospect if it meets the campaign minimum score OR has a strong
    Pluggedspace Opportunity Score (>= 45), has a valid contact route, is a genuine
    operating business, and is not a competitor/software vendor.
    """
    opportunity_score = getattr(company, 'opportunity_score', 0) or 0
    total_score = scoring_result.get('total_score', 0)
    campaign_min = getattr(campaign, 'minimum_score', 12)

    # Lead qualifies if 20-point score meets campaign threshold OR Opportunity Score is >= 45
    score_qualified = (total_score >= campaign_min) or (opportunity_score >= 45)
    if not score_qualified:
        return False

    if not _looks_like_operating_company(company):
        return False

    # Reject companies that SELL the solution (software/platform vendors,
    # competitors) rather than operating companies that would buy it.
    if _sells_the_solution(company):
        return False

    # Email is best, but a published phone or LinkedIn route is still actionable
    # and should not be discarded as if it were an anonymous search result.
    has_contact_route = bool(
        company.email or company.phone
        or (primary_contact and (primary_contact.email or primary_contact.phone or primary_contact.linkedin_url))
    )
    if not has_contact_route:
        return False

    # Must be supported by evidence or verified operating company profile
    has_evidence_or_profile = bool(
        any(getattr(e, 'confidence', 0) >= 0.5 for e in evidence_list)
        or (company.description and len(company.description) >= 20)
        or company.website_verified
    )
    return has_evidence_or_profile


def _looks_like_operating_company(company) -> bool:
    """Reject content pages, academic portals, and think tanks that slipped through discovery."""
    domain = (company.domain or '').lower()
    identity = f"{company.name} {domain}".lower()

    # Reject non-commercial or government/academic TLDs
    if domain.endswith(('.edu', '.gov', '.mil', '.org.za', '.gov.ng', '.gov.za', '.ac.za', '.edu.ng')):
        # Allow trusted commercial orgs if needed, otherwise reject non-commercial domains
        if not any(keep in domain for keep in ('logistics', 'express', 'freight', 'transport', 'supply')):
            return False

    content_terms = (
        'market share', 'market trends', 'market outlook', 'industry analysis',
        'industry statistics', 'growth report', 'market report', 'research report',
        'top startups', 'startups in ', 'latest jobs', 'careers portal',
        'press release', 'newsroom', 'what is ', 'how to ', 'template',
        'directory', 'reviews |', 'ranking', 'whitepaper', 'insights',
        # Article / report / portal / document indicators
        'trends', 'outlook', 'overview', 'report', 'advice', 'pdf',
        'companies manufacturers', 'suppliers in', 'market forecast',
        'industry outlook', 'sector expertise', 'programme',
        # Event / job-posting / portal / guide indicators
        'event', 'trade fair', 'job posting', 'warehouse manager',
        'operational guide', 'cluster website', 'logistics cluster',
        # Think tanks / policy / academic indicators
        'think tank', 'united nations', 'economic commission', 'development programme',
        'policy brief', 'working paper', 'academic paper', 'journal of',
    )
    blocked_domains = (
        'statista.', 'researchandmarkets.', 'mordorintelligence.', 'ibisworld.',
        'grandviewresearch.', 'imarcgroup.', 'reportlinker.', 'market.us',
        'goodfirms.', 'startupmap', 'slashdot.', 'investopedia.', 'yahoo.',
        'newsroom.', 'worldcargonews.', 'aviationweek.', 'splash247.',
        'brookings.', 'uneca.', 'ettg.', 'odoo.',
    )
    if any(term in identity for term in content_terms) or any(
        domain in identity for domain in blocked_domains
    ):
        return False

    # Reuse the discovery-stage vendor/publisher blocklist so re-scoring and
    # dashboard metrics stay consistent with the discovery gate.
    try:
        from services.company_extractor import CompanyExtractor
        vendor_domains = CompanyExtractor.VENDOR_OR_PUBLISHER_DOMAINS
        if any(vendor in identity for vendor in vendor_domains):
            return False
    except Exception:
        pass

    return True


def _sells_the_solution(company) -> bool:
    """
    Detect companies whose core offer is the solution itself (software/platform
    vendors, automation providers, consultancies) — i.e. competitors rather than
    prospects. Uses the company description and structured data.
    """
    text = ' '.join([
        company.description or '',
        company.name or '',
        company.domain or '',
    ]).lower()

    seller_phrases = (
        'logistics automation company', 'logistics automation software',
        'supply chain automation software', 'we provide', 'we offer',
        'our platform', 'our software', 'saas', 'software as a service',
        'solutions provider', 'technology solutions', 'automation solutions',
        'workflow automation platform', 'rpa', 'robotic process automation',
        'agentic ai', 'ai agents', 'no-code', 'low-code', 'bpm', 'erp software',
        'cloud platform', 'api platform', 'developer platform',
        'we build automation software', 'we sell logistics software',
        # Additional vendor / consultancy / solution-seller indicators
        'erp solutions', 'enterprise asset management', 'iot solutions',
        'smart factory', 'industrial automation', 'real-time reporting',
        'sector expertise', 'management consulting', 'advisory services',
        # Tracking / monitoring / CRM / automation software vendors
        'vehicle tracking', 'fleet management', 'parcel tracking',
        'freight forwarding software', 'transportation management system',
        'customer service automation', 'ai crm', 'workflow platform',
        'asset monitoring', 'tracking system', 'anti-theft vehicle tracking',
    )

    # Require at least two strong seller signals to avoid false positives on
    # legitimate operators that merely mention automation.
    hits = sum(1 for phrase in seller_phrases if phrase in text)
    return hits >= 2


def _build_outreach_angle(solution: str, problem: str) -> str:
    return f"Position {solution} to address {problem}."


@shared_task
def requalify_campaign_leads_task(campaign_id):
    """Re-score existing campaign records after qualification rules change."""
    campaign = Campaign.objects.get(id=campaign_id)
    company_ids = Lead.objects.filter(campaign=campaign).values_list('company_id', flat=True)
    queued = 0
    for company_id in company_ids:
        score_company_task.delay(company_id, campaign.id)
        queued += 1
    return {'campaign_id': campaign_id, 'companies_queued': queued}


def generate_outreach_for_lead(lead: Lead):
    try:
        generator = OutreachGenerator()
        draft_data = generator.generate_outreach(lead, channel='email')

        OutreachDraft.objects.create(
            lead=lead,
            subject=draft_data.get('subject', ''),
            body=draft_data.get('body', ''),
            channel='email',
            ai_generated=True,
            ai_model_used=draft_data.get('model', 'unknown')
        )

        logger.info(f"Outreach draft created for lead {lead.id}")
    except Exception as e:
        logger.error(f"Error generating outreach for lead {lead.id}: {str(e)}")
