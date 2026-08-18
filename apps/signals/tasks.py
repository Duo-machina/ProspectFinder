from celery import shared_task
from .models import Evidence, SignalConfiguration
from apps.companies.models import Company
from apps.enrichment.models import CompanyData
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=2)
def detect_signals_task(self, company_id, campaign_id=None):
    """
    Detect buying signals from company data and create evidence records.
    """
    try:
        company = Company.objects.get(id=company_id)
        
        # Get company structured data
        company_data = company.structured_data.order_by('-last_analyzed_at').first()
        if not company_data:
            logger.info(f"No structured data for company {company.name}, skipping signal detection")
            if campaign_id:
                from apps.scoring.tasks import score_company_task
                score_company_task.delay(company_id, campaign_id)
            return {'company_id': company_id, 'signals_detected': 0}
        
        # Get active signal configurations
        signal_configs = SignalConfiguration.objects.filter(active=True)
        
        signals_detected = 0
        
        for config in signal_configs:
            # Check for signal in company data
            if check_signal(config, company_data, company):
                Evidence.objects.create(
                    company=company,
                    evidence_type=config.signal_type,
                    title=f"{config.signal_type} detected",
                    description=f"Signal detected based on {config.signal_type} configuration",
                    source_url=f"https://{company.domain}" if company.domain else '',
                    source_name='Website Analysis',
                    confidence=0.7  # Default confidence for rule-based detection
                )
                signals_detected += 1

        # Always produce a small amount of deterministic website evidence when
        # no signal configuration matched. This keeps scoring explainable even
        # when the admin has not seeded SignalConfiguration rows yet.
        text = ' '.join([
            company_data.business_description or '',
            *company_data.services_offered,
            *company_data.open_positions,
        ]).lower()
        fallback_signals = []
        if company_data.has_careers_page and company_data.open_positions:
            fallback_signals.append(('hiring', 'Open roles published on company website'))
        if any(word in text for word in ('software', 'technology', 'digital', 'platform', 'system')):
            fallback_signals.append(('technology', 'Technology or platform activity found on website'))
        if any(word in text for word in ('manual', 'process', 'dispatch', 'tracking', 'support', 'operation')):
            fallback_signals.append(('manual_process', 'Operational process language found on website'))
        for evidence_type, title in fallback_signals:
            if not Evidence.objects.filter(company=company, evidence_type=evidence_type, title=title).exists():
                Evidence.objects.create(
                    company=company,
                    evidence_type=evidence_type,
                    title=title,
                    description=company_data.business_description[:1000],
                    source_url=f"https://{company.domain}" if company.domain else '',
                    source_name='Website Analysis',
                    confidence=0.65,
                )
                signals_detected += 1
        
        logger.info(f"Signal detection completed for {company.name}: {signals_detected} signals detected")

        # Continue to AI analysis and scoring if campaign context is available
        analyze_with_ai_task.delay(company_id, campaign_id)
        return {'company_id': company_id, 'signals_detected': signals_detected}
        
    except Company.DoesNotExist:
        logger.error(f"Company {company_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in detect_signals_task: {str(e)}")
        raise self.retry(exc=e, countdown=60)


def check_signal(config, company_data, company):
    """
    Check if a signal is present in company data.
    """
    signal_type = config.signal_type
    keywords = config.keywords or []
    phrases = config.phrases or []
    
    # Combine all text content for analysis
    text_content = []
    
    if company_data.business_description:
        text_content.append(company_data.business_description.lower())
    
    for service in company_data.services_offered:
        text_content.append(service.lower())
    
    for position in company_data.open_positions:
        text_content.append(position.lower())
    
    # Check keywords
    for keyword in keywords:
        keyword_lower = keyword.lower()
        for content in text_content:
            if keyword_lower in content:
                return True
    
    # Check phrases
    for phrase in phrases:
        phrase_lower = phrase.lower()
        for content in text_content:
            if phrase_lower in content:
                return True
    
    # Specific signal type checks
    if signal_type == 'hiring':
        return company_data.has_careers_page and len(company_data.open_positions) > 0
    
    if signal_type == 'multi_location':
        # Check if company has multiple locations mentioned
        if company_data.contact_methods.get('address'):
            address = company_data.contact_methods['address']
            return ',' in address or 'branches' in address.lower()
    
    return False


@shared_task(bind=True, max_retries=2)
def analyze_with_ai_task(self, company_id, campaign_id=None):
    """
    Use AI to analyze company data and detect complex signals.
    This is more expensive but can detect nuanced patterns.
    """
    try:
        company = Company.objects.get(id=company_id)
        
        # Get company enrichment data
        try:
            enrichment = company.enrichments.filter(status='completed').first()
            company_data = company.structured_data.first()
        except:
            logger.info(f"No enrichment data for company {company.name}, skipping AI analysis")
            return {'company_id': company_id, 'ai_analysis': False}
        
        # Prepare context for AI analysis
        context = {
            'company_name': company.name,
            'industry': company.industry,
            'description': company.description,
            'business_description': company_data.business_description if company_data else '',
            'services': company_data.services_offered if company_data else [],
            'careers': company_data.open_positions if company_data else []
        }
        
        # Import AI analysis service
        from services.ai_analyzer import AIAnalyzer
        
        analyzer = AIAnalyzer()
        analysis = analyzer.analyze_company(context)
        
        # Create evidence from AI analysis
        if analysis.get('buying_signals'):
            for signal in analysis['buying_signals']:
                Evidence.objects.create(
                    company=company,
                    evidence_type=signal.get('type', 'other'),
                    title=signal.get('title', 'AI Detected Signal'),
                    description=signal.get('description', ''),
                    source_url=f"https://{company.domain}" if company.domain else '',
                    source_name='AI Analysis',
                    confidence=signal.get('confidence', 0.5)
                )
        
        # Create evidence for the Preliminary Audit
        audit = analysis.get('preliminary_audit')
        if audit:
            Evidence.objects.create(
                company=company,
                evidence_type='audit_finding',
                title='Preliminary Technical Audit',
                description=(
                    f"Observed Bottlenecks: {audit.get('observed_bottlenecks', 'N/A')}\n\n"
                    f"Hypothesized Leakage: {audit.get('hypothesized_leakage', 'N/A')}\n\n"
                    f"Recommended Audit Focus: {audit.get('audit_focus', 'N/A')}"
                ),
                source_url=f"https://{company.domain}" if company.domain else '',
                source_name='AI Preliminary Audit',
                confidence=0.9
            )
        
        logger.info(f"AI analysis completed for {company.name}")

        # Continue to lead scoring after AI analysis
        from apps.scoring.tasks import score_company_task
        score_company_task.delay(company_id, campaign_id)
        return {'company_id': company_id, 'ai_analysis': True, 'signals_detected': len(analysis.get('buying_signals', []))}
        
    except Company.DoesNotExist:
        logger.error(f"Company {company_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in analyze_with_ai_task: {str(e)}")
        raise self.retry(exc=e, countdown=60)
