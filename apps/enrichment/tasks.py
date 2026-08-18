from celery import shared_task
from .models import WebsiteEnrichment, CompanyData
from apps.companies.models import Company
from apps.contacts.models import Contact
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def enrich_company_task(self, company_id, campaign_id=None):
    """
    Enrich company data by crawling and analyzing their website.
    """
    try:
        company = Company.objects.get(id=company_id)
        
        # Check if enrichment is needed based on cache period
        from django.conf import settings
        cache_days = getattr(settings, 'COMPANY_ENRICHMENT_CACHE_DAYS', 30)
        
        if not company.should_enrich(cache_days):
            logger.info(f"Company {company.name} recently enriched; reusing enrichment for scoring")
            # A campaign rerun must still continue through scoring. Previously this
            # early return made cached companies disappear from later campaign runs.
            from apps.signals.tasks import detect_signals_task
            detect_signals_task.delay(company_id, campaign_id)
            return {'company_id': company_id, 'skipped': True, 'reused_for_scoring': True}
        
        # Create enrichment record
        enrichment = WebsiteEnrichment.objects.create(
            company=company,
            url=f"https://{company.domain}" if company.domain else '',
            status='pending'
        )
        
        enrichment.mark_started()
        
        # Import website crawler service
        from services.website_crawler import WebsiteCrawler
        
        crawler = WebsiteCrawler()
        crawled_data = crawler.crawl_website(enrichment.url)
        
        # Store crawled content
        enrichment.homepage_content = crawled_data.get('homepage', {})
        enrichment.about_content = crawled_data.get('about', {})
        enrichment.services_content = crawled_data.get('services', {})
        enrichment.careers_content = crawled_data.get('careers', {})
        enrichment.contact_content = crawled_data.get('contact', {})
        enrichment.pages_crawled = crawled_data.get('pages_crawled', 0)
        enrichment.pages_analyzed = crawled_data.get('pages_analyzed', 0)
        
        # Extract structured data
        structured_data = extract_structured_data(crawled_data, company)
        
        # Update or create company data
        CompanyData.objects.update_or_create(
            company=company,
            defaults=structured_data
        )
        
        enrichment.mark_completed()
        
        # Update company enrichment timestamp
        from django.utils import timezone
        company.last_enriched_at = timezone.now()
        company.website_verified = True
        # A public company inbox/phone is the minimum contact route for a lead.
        # Keep existing data when the crawler did not find a better value.
        contact_methods = structured_data.get('contact_methods', {})
        company.email = company.email or contact_methods.get('email', '')
        company.phone = company.phone or contact_methods.get('phone', '')
        company.save(update_fields=['last_enriched_at', 'website_verified', 'email', 'phone', 'updated_at'])
        sync_website_contacts(company, structured_data.get('key_personnel', []))
        
        # Trigger signal detection and keep campaign context for scoring
        from apps.signals.tasks import detect_signals_task
        detect_signals_task.delay(company_id, campaign_id)
        
        logger.info(f"Enrichment completed for company: {company.name}")
        return {'company_id': company_id, 'pages_crawled': enrichment.pages_crawled}
        
    except Company.DoesNotExist:
        logger.error(f"Company {company_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in enrich_company_task: {str(e)}")
        if enrichment:
            enrichment.mark_failed(str(e))
        raise self.retry(exc=e, countdown=60)


def extract_structured_data(crawled_data, company):
    """
    Extract structured data from crawled content.
    """
    structured_data = {
        'business_description': '',
        'services_offered': [],
        'products_offered': [],
        'team_size_estimate': None,
        'key_personnel': [],
        'technologies_used': [],
        'technology_stack': {},
        'has_careers_page': False,
        'open_positions': [],
        'has_blog': False,
        'has_news_section': False,
        'contact_methods': {}
    }
    
    # Extract business description
    homepage = crawled_data.get('homepage', {})
    about = crawled_data.get('about', {})
    
    pages = [crawled_data.get(name, {}) for name in ('homepage', 'about', 'services', 'careers', 'contact')]

    if about.get('description'):
        structured_data['business_description'] = about['description']
    elif homepage.get('description'):
        structured_data['business_description'] = homepage['description']
    else:
        structured_data['business_description'] = next(
            (page.get('content', '')[:1000] for page in pages if page.get('content')), ''
        )
    
    # Extract services
    services = crawled_data.get('services', {})
    structured_data['services_offered'] = list(dict.fromkeys(
        services.get('headings', []) + services.get('services_list', [])
    ))[:30]
    
    # Extract careers information
    careers = crawled_data.get('careers', {})
    if careers:
        structured_data['has_careers_page'] = True
        structured_data['open_positions'] = list(dict.fromkeys(
            careers.get('open_positions', []) + careers.get('headings', [])
        ))[:30]
        if careers.get('team_size'):
            structured_data['team_size_estimate'] = careers['team_size']
    
    # Extract contact information
    contact = crawled_data.get('contact', {})
    public_contact_source = next((page for page in pages if page.get('email') or page.get('phone')), contact or homepage)
    structured_data['contact_methods'] = {
        'email': public_contact_source.get('email', ''),
        'phone': public_contact_source.get('phone', ''),
        'address': contact.get('address', ''),
        'social_media': contact.get('social_media', {}),
    }
    structured_data['key_personnel'] = [
        person for page in pages for person in page.get('people', [])
    ][:30]
    
    # Check for blog/news
    if crawled_data.get('blog'):
        structured_data['has_blog'] = True
    if crawled_data.get('news'):
        structured_data['has_news_section'] = True
    
    return structured_data


def sync_website_contacts(company, people):
    """Persist public JSON-LD contacts without inventing personal data."""
    for person in people:
        email = person.get('email', '').strip()
        name_filter = {
            'company': company,
            'first_name': person.get('first_name', ''),
            'last_name': person.get('last_name', ''),
        }
        contact = Contact.objects.filter(**name_filter).first()
        if contact:
            updates = {
                key: value for key, value in {
                    'job_title': person.get('job_title', ''),
                    'email': email,
                    'phone': person.get('phone', ''),
                    'linkedin_url': person.get('linkedin_url', ''),
                    'verified': True,
                    'is_decision_maker': any(role in person.get('job_title', '').lower() for role in ('ceo', 'chief', 'founder', 'owner', 'director', 'head')),
                }.items() if value
            }
            if updates:
                Contact.objects.filter(pk=contact.pk).update(**updates)
            continue

        Contact.objects.create(
            company=company,
            first_name=person.get('first_name', 'Unknown') or 'Unknown',
            last_name=person.get('last_name', ''),
            job_title=person.get('job_title', '') or 'Company representative',
            email=email,
            phone=person.get('phone', ''),
            linkedin_url=person.get('linkedin_url', ''),
            source='website',
            verified=True,
            is_decision_maker=any(role in person.get('job_title', '').lower() for role in ('ceo', 'chief', 'founder', 'owner', 'director', 'head')),
        )
