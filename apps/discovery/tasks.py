from config import settings
from celery import shared_task
from urllib.parse import urlparse, urlsplit, urlunsplit
from .models import SearchJob, SearchResult
from apps.campaigns.models import Campaign
from apps.companies.models import Company
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def discover_campaign_task(self, campaign_id):
    """
    Main task to discover companies for a campaign.
    This orchestrates the entire discovery process.
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        logger.info(f"Starting discovery for campaign: {campaign.name}")
        
        # Generate search queries based on campaign parameters
        queries = generate_search_queries(campaign)
        
        # Execute searches for each query
        provider = getattr(settings, 'SEARCH_API_PROVIDER', 'tavily')
        for query in queries:
            search_job = SearchJob.objects.create(
                campaign=campaign,
                query=query,
                provider=provider
            )
            
            # Execute search
            execute_search_task.delay(search_job.id)
        
        logger.info(f"Discovery initiated for campaign: {campaign.name}")
        return {'campaign_id': campaign_id, 'queries_generated': len(queries)}
        
    except Campaign.DoesNotExist:
        logger.error(f"Campaign {campaign_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in discover_campaign_task: {str(e)}")
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3)
def execute_search_task(self, search_job_id):
    """
    Execute a single search job using the configured search provider.
    """
    try:
        search_job = SearchJob.objects.get(id=search_job_id)
        search_job.mark_started()
        
        # Import search provider service
        from services.search_providers import SearchProviderFactory
        
        provider = SearchProviderFactory.get_provider(search_job.provider)
        results = provider.search(search_job.query, limit=10)
        
        # Store results
        results_count = 0
        seen_urls = set()
        for result in results:
            raw_url = result.get('url', '')
            parsed = urlsplit(raw_url)
            normalized_url = urlunsplit((parsed.scheme, parsed.netloc.lower(), parsed.path.rstrip('/'), '', ''))
            if not normalized_url or normalized_url in seen_urls:
                continue
            seen_urls.add(normalized_url)
            SearchResult.objects.create(
                search_job=search_job,
                title=result.get('title', '')[:500],
                url=normalized_url[:2000],
                snippet=result.get('snippet', ''),
                source=result.get('source', '')[:100],
                published_date=result.get('published_date')
            )
            results_count += 1
        
        search_job.mark_completed(results_count)
        
        # Trigger company extraction for unprocessed results
        for result in search_job.results.filter(processed=False):
            extract_company_task.delay(result.id)
        
        logger.info(f"Search completed: {search_job.query} - {results_count} results")
        return {'search_job_id': search_job_id, 'results_count': results_count}
        
    except SearchJob.DoesNotExist:
        logger.error(f"SearchJob {search_job_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in execute_search_task: {str(e)}")
        if search_job:
            search_job.mark_failed(str(e))
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=2)
def extract_company_task(self, search_result_id):
    """
    Extract company information from a search result.
    """
    try:
        search_result = SearchResult.objects.get(id=search_result_id)

        # Import company extraction service
        from services.company_extractor import CompanyExtractor

        extractor = CompanyExtractor()
        result_domain = urlparse(search_result.url).netloc.replace('www.', '')
        if (
            extractor.should_skip_domain(result_domain)
            or extractor.is_article_or_directory_page(search_result.title, search_result.url)
        ):
            search_result.processed = True
            search_result.save(update_fields=['processed'])
            return {
                'search_result_id': search_result_id,
                'company_extracted': False,
                'reason': 'non_company_search_result',
            }

        company_data = extractor.extract_from_url(search_result.url)

        company = None
        if company_data and company_data.get('is_company'):
            # Enforce the campaign's target geography. Companies clearly outside
            # the target locations are not prospects for this campaign and should
            # not be enriched/scored. Unknown country is allowed through so we
            # don't discard valid local operators whose country wasn't detected.
            campaign = search_result.search_job.campaign
            if not _is_in_target_geography(company_data.get('country', ''), campaign.locations):
                search_result.processed = True
                search_result.save(update_fields=['processed'])
                return {
                    'search_result_id': search_result_id,
                    'company_extracted': False,
                    'reason': 'out_of_geography',
                }

            company, created = Company.objects.update_or_create(
                domain=company_data.get('domain'),
                defaults={
                    'name': company_data.get('name', ''),
                    'legal_name': company_data.get('legal_name', ''),
                    'industry': company_data.get('industry', ''),
                    'country': company_data.get('country', ''),
                    'city': company_data.get('city', ''),
                    'description': company_data.get('description', ''),
                    'linkedin_url': company_data.get('linkedin_url', ''),
                    'website_verified': True
                }
            )
            # Do not erase a contact route found by an earlier crawl when this
            # search result has no email/phone of its own.
            contact_updates = {}
            if company_data.get('email') and not company.email:
                contact_updates['email'] = company_data['email']
            if company_data.get('phone') and not company.phone:
                contact_updates['phone'] = company_data['phone']
            if contact_updates:
                for field, value in contact_updates.items():
                    setattr(company, field, value)
                company.save(update_fields=[*contact_updates.keys(), 'updated_at'])

            # Update campaign statistics
            campaign = search_result.search_job.campaign
            if created:
                campaign.total_companies_found += 1
                campaign.save()

            # Automatically continue the pipeline into enrichment
            from apps.enrichment.tasks import enrich_company_task
            enrich_company_task.delay(company.id, campaign.id)

        # Mark result as processed no matter what
        search_result.processed = True
        search_result.save()

        logger.info(f"Company extraction completed for: {search_result.url}")
        return {'search_result_id': search_result_id, 'company_extracted': bool(company_data)}

    except SearchResult.DoesNotExist:
        logger.error(f"SearchResult {search_result_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in extract_company_task: {str(e)}")
        raise self.retry(exc=e, countdown=60)


def generate_search_queries(campaign):
    """
    Generate search queries based on campaign parameters.
    Filtering for social media, blogs, and directories is handled downstream
    by CompanyExtractor.
    """
    queries = []
    industry = campaign.industry.lower()
    locations = [loc.strip() for loc in (campaign.locations or []) if loc.strip()]

    # Add custom search terms if provided
    if campaign.search_terms:
        for term in campaign.search_terms:
            queries.append(f"{term}")

    # Base company searches
    if locations:
        for location in locations:
            queries.append(f"{industry} company {location} contact")
            queries.append(f"{industry} provider {location} about us")
            queries.append(f"top {industry} companies {location}")
            for pain_point in campaign.pain_points:
                queries.append(f"{industry} {location} {pain_point}")
            for signal in campaign.buying_signals:
                queries.append(f"{industry} {location} {signal}")
    else:
        queries.append(f"{industry} companies contact")
        queries.append(f"{industry} service providers about us")
        queries.append(f"top {industry} companies")
        for pain_point in campaign.pain_points:
            queries.append(f"{industry} {pain_point}")
        for signal in campaign.buying_signals:
            queries.append(f"{industry} {signal}")

    # Remove duplicates and limit
    queries = list(set(queries))
    return queries[:50]


def _is_in_target_geography(country: str, locations) -> bool:
    """
    Return True if the extracted company country is within the campaign's target
    locations. An empty/unknown country is allowed through (we don't want to
    discard valid operators whose country wasn't detected). If no locations are
    specified, all countries are accepted.
    """
    country = (country or '').strip().lower()
    if not country:
        return True

    normalized_locations = [str(loc).strip().lower() for loc in (locations or []) if str(loc).strip()]
    if not normalized_locations:
        return True

    for loc in normalized_locations:
        if loc in country or country in loc:
            return True

    return False
