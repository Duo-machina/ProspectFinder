"""
Company extraction service for identifying companies from URLs and content.
"""
import re
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional


class CompanyExtractor:
    """Extract company information from URLs and web content"""

    # Domains that are software/platform vendors, publishers, directories or
    # news sites — they are NOT operating companies that would buy our services.
    # These are treated as non-prospects at discovery time.
    VENDOR_OR_PUBLISHER_DOMAINS = (
        # Software / automation / platform vendors (competitors or solution sellers)
        'appian.com', 'blueprism.com', 'moxa.com', 'ifactoryapp.com', 'locus.sh',
        'tapnet.co.za', 'logitrak.africa', 'its4logistics.com', 'ssc.com',
        'pega.com', 'uipath.com', 'automationanywhere.com', 'celonis.com',
        'servicenow.com', 'salesforce.com', 'oracle.com', 'sap.com', 'microsoft.com',
        'ibm.com', 'aws.amazon.com', 'azure.microsoft.com', 'googlecloud.com',
        # Publishers / academic / directories / news / portals
        'mdpi.com', 'weforum.org', 'sourceforge.net', 'f6s.com', 'aviationweek.com',
        'cbps.canon.com', 'canon.com', 'statista.com', 'researchandmarkets.com',
        'mordorintelligence.com', 'ibisworld.com', 'grandviewresearch.com',
        'imarcgroup.com', 'reportlinker.com', 'market.us', 'goodfirms.com',
        'startupmapafrica.com', 'slashdot.org', 'investopedia.com', 'yahoo.com',
        'newsroom.', 'worldcargonews.com', 'splash247.com', 'globenewswire.com',
        'prnewswire.com', 'businesswire.com', 'reuters.com', 'bloomberg.com',
        'cnbc.com', 'forbes.com', 'techcrunch.com', 'venturebeat.com',
        # Global logistics HQs with no local operating entity (out of target geo)
        'geodis.com', 'rhenus.group', 'dhl.com', 'fedex.com', 'ups.com',
        'maersk.com', 'kuehne-nagel.com', 'dsv.com', 'cevalogistics.com',
        'xpo.com', 'coyote.com', 'c.h.robinson.com', 'jbhunt.com',
        # Additional publishers / document sites / forums / portals / consultancies
        'academic.oup.com', 'scribd.com', 'nairaland.com', 'devtracker.fcdo.gov.uk',
        'oxmaint.com', 'industrialnetworking.com', 'manufacturingafrica.org',
        'pkf.co.za', 'spapepl.com', 'all-for-one.com', 'sscg-group.com',
        'primespectrum.com', 'kenresearch.com', 'nice.com', 'theafricareport.com',
        'cips.org', 'ifica.co.za', 'brookings.edu', 'uneca.org', 'ettg.eu',
        'hyperion-consulting.io',
        # Vendors selling tracking / monitoring / CRM / automation / ERP software
        'assetwatch.com', 'creatio.com', 'cartrack.ng', 'parcelsapp.com',
        'freshworks.com', 'freightmate.ai', 'logistaas.com', 'autotrackerng.com',
        'aircargoafrica.aero', 'talent-soft.com', 'logcluster.org',
        'focussoftnet.com', 'emerson.com', 'odoo.com',
    )

    # Content patterns that indicate the page is a vendor selling the solution
    # (a competitor) rather than an operating company that would buy it.
    VENDOR_CONTENT_PATTERNS = (
        'logistics automation company', 'logistics automation software',
        'supply chain automation software', 'we provide', 'we offer',
        'our platform', 'our software', 'saas', 'software as a service',
        'solutions provider', 'technology solutions', 'automation solutions',
        'workflow automation platform', 'rpa', 'robotic process automation',
        'agentic ai', 'ai agents', 'no-code', 'low-code', 'bpm', 'erp software',
        'cloud platform', 'api platform', 'developer platform',
    )

    def extract_from_url(self, url: str) -> Optional[Dict]:
        """
        Extract company information from a URL.
        Returns None if not a company or extraction fails.
        """
        try:
            # Parse URL to get domain
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.replace('www.', '')

            # Skip certain domains
            if self.should_skip_domain(domain):
                return None

            # Fetch page content
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            soup = None
            page_title = ""
            try:
                response = requests.get(url, timeout=10, headers=headers)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    page_title = soup.title.get_text().lower() if soup.title else ""
            except Exception as req_err:
                soup = None

            if page_title and self.is_article_or_directory_page(page_title, url):
                return None

            if soup:
                # Reject vendor/publisher pages (competitors, not prospects)
                if self.is_vendor_or_publisher_page(soup, url, page_title):
                    return None

                company_data = {
                    'is_company': self.is_company_page(soup, url),
                    'name': self.extract_company_name(soup, url),
                    'domain': domain,
                    'legal_name': self.extract_legal_name(soup),
                    'industry': self.extract_industry(soup),
                    'country': self.extract_country(soup, url),
                    'city': self.extract_city(soup),
                    'description': self.extract_description(soup),
                    'linkedin_url': self.extract_linkedin_url(soup),
                    'email': self.extract_public_email(soup),
                    'phone': (self.extract_public_phone(soup) or '')[:255],
                }
            else:
                clean_name = domain.split('.')[0].replace('-', ' ').title()
                company_data = {
                    'is_company': True,
                    'name': clean_name,
                    'domain': domain,
                    'legal_name': clean_name,
                    'industry': '',
                    'country': '',
                    'city': '',
                    'description': f"Company website: {domain}",
                    'linkedin_url': '',
                    'email': '',
                    'phone': '',
                }

            # Only return if it appears to be a company
            if company_data['is_company']:
                return company_data

            return None

        except Exception as e:
            print(f"Error extracting from {url}: {str(e)}")
            return None

    def should_skip_domain(self, domain: str) -> bool:
        """Skip certain domains (social media, directories, etc.)"""
        normalized_domain = (domain or '').lower().strip()
        if normalized_domain.startswith(('blog.', 'news.', 'jobs.', 'careers.', 'press.')):
            return True
        skip_domains = [
            'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
            'youtube.com', 'wikipedia.org', 'amazon.com', 'alibaba.com',
            'yellowpages.com', 'yelp.com', 'tripadvisor.com',
            'clutch.co', 'mondaq.com', 'netsuite.com', 'shopify.com',
            'glassdoor.com', 'indeed.com', 'crunchbase.com',
            'medium.com', 'forbes.com', 'entrepreneur.com', 'techcrunch.com',
            'bbc.com', 'cnn.com', 'theverge.com', 'zdnet.com',
            'zoominfo.com', 'manta.com', 'dnb.com', 'hoovers.com',
            'businesswire.com', 'prnewswire.com', 'rss.com', 'investopedia.com',
            'yahoo.com', 'goodfirms.co', 'slashdot.org', 'edupstairs.org',
            'startupmapafrica.com', 'ankasam.org', 'clustdoc.com'
        ]

        # Also skip known vendor/publisher domains
        skip_domains = list(skip_domains) + list(self.VENDOR_OR_PUBLISHER_DOMAINS)

        return any(skip_domain in normalized_domain for skip_domain in skip_domains)

    def is_vendor_or_publisher_page(self, soup, url: str, page_title: str = '') -> bool:
        """
        Reject pages that are software/platform vendors, publishers, directories
        or news sites — i.e. companies that SELL the solution (competitors) or
        content sites, rather than operating companies that would buy it.
        """
        page_text = soup.get_text(' ', strip=True).lower() if soup else ''
        title = (page_title or '').lower()
        url_lower = url.lower()

        # Strong vendor signals in title or URL
        vendor_title_indicators = (
            'software', 'platform', 'saas', 'automation software',
            'workflow automation', 'rpa', 'bpm', 'api platform',
            'developer platform', 'cloud platform', 'no-code', 'low-code',
        )
        if any(ind in title for ind in vendor_title_indicators):
            return True

        # Count vendor content patterns; require a strong signal to avoid
        # false positives on legitimate operators that mention automation.
        vendor_hits = sum(1 for pattern in self.VENDOR_CONTENT_PATTERNS if pattern in page_text)
        if vendor_hits >= 2:
            return True

        # A single very strong "we sell this" phrase is enough
        strong_seller_phrases = (
            'we provide logistics automation', 'we sell logistics software',
            'our logistics automation platform', 'logistics automation company',
            'supply chain automation company', 'we build automation software',
        )
        if any(phrase in page_text for phrase in strong_seller_phrases):
            return True

        return False

    def is_article_or_directory_page(self, page_title: str, url: str) -> bool:
        """Reject search results that are content pages, not prospect websites."""
        title = (page_title or '').lower()
        path = urlparse(url).path.lower().rstrip('/')

        strong_article_title_indicators = [
            'top 10', 'best companies', 'ranking of', 'directory of',
            'list of companies', 'how to ', 'market report', 'market outlook',
            'latest jobs', 'careers at', 'reviews of'
        ]
        if any(item in title for item in strong_article_title_indicators):
            return True

        blocked_paths = [
            '/blog', '/article', '/news', '/press', '/insights', '/resources',
            '/category', '/tag', '/author', '/directory', '/jobs', '/careers',
            '/story', '/updates'
        ]
        return any(path.startswith(path_part) or f"/{path_part}" in path for path_part in blocked_paths)

    def is_company_page(self, soup, url: str) -> bool:
        """Determine if page appears to be a company website"""
        # Negative indicators - if these are present, it's likely an article/blog/directory
        negative_indicators = [
            'top 10', 'best companies', 'guide to', 'how to obtain',
            'ranking', 'list of', 'category:', 'blog',
            'articles', 'news section', 'case study', 'press release',
            'white paper', 'ebook', 'insights', 'resources', 'newsletter',
            'read more', 'author', 'opinion', 'interview', 'feature',
            'product review', 'product comparison', 'directory', 'listicle',
            'learnership', 'training', 'course', 'playbook', 'template',
            'market outlook', 'market report', 'companies in the area',
            'what is logistics'
        ]

        negative_url_parts = [
            '/blog', '/news', '/article', '/press', '/case-study',
            '/insights', '/resources', '/updates', '/events', '/stories',
            '/category', '/tag', '/author', '/directory', '/faq', '/help'
        ]

        page_title = soup.title.get_text().lower() if soup.title else ""
        page_text = soup.get_text().lower()
        page_url = url.lower()

        # Reject pages with strong negative signals in title or URL. Do not reject
        # a whole site merely because its navigation contains words like "blog"
        # or "read more".
        if any(indicator in page_title for indicator in negative_indicators):
            return False
        if any(part in page_url for part in negative_url_parts):
            return False

        article_markers = ('table of contents', 'published by', 'reading time', 'author:')
        if sum(marker in page_text for marker in article_markers) >= 2:
            return False

        # If the page declares itself as an article, skip it
        og_type = soup.find('meta', property='og:type')
        if og_type and og_type.get('content', '').lower() in ['article', 'blog', 'news']:
            return False

        # Check for company indicators
        company_indicators = [
            'about us', 'our company', 'who we are', 'our story',
            'services', 'products', 'contact us', 'careers', 'jobs',
            'privacy policy', 'terms of service', 'headquarters',
            'clients', 'industries', 'solutions', 'contact information'
        ]

        indicator_count = sum(1 for indicator in company_indicators if indicator in page_text)

        has_navigation = bool(soup.find('nav'))
        has_footer = bool(soup.find('footer'))
        has_contact_section = bool(soup.find(string=re.compile('contact', re.I)))
        has_organization_schema = any(
            'organization' in script.get_text().lower()
            for script in soup.find_all('script', type='application/ld+json')
        )

        # Require evidence for an actual company page
        if has_organization_schema or indicator_count >= 1:
            return True

        if (has_navigation or has_footer or has_contact_section) or (self.extract_public_email(soup) or self.extract_public_phone(soup)):
            return True

        return False

    def extract_company_name(self, soup, url: str) -> str:
        """Extract company name from page"""
        # Try title tag first
        title = soup.find('title')
        if title:
            title_text = title.get_text().strip()
            # Remove common suffixes
            for suffix in [' - Home', ' | Home', ' - Official Site', ' | Official Site']:
                title_text = title_text.replace(suffix, '')
            return title_text[:100]  # Limit length

        # Try meta og:title
        og_title = soup.find('meta', property='og:title')
        if og_title:
            return og_title.get('content', '')[:100]

        # Fallback to domain name
        domain = urlparse(url).netloc.replace('www.', '').split('.')[0]
        return domain.title()

    def extract_legal_name(self, soup) -> str:
        """Extract legal company name"""
        # Look for legal name in footer or about section
        footer = soup.find('footer')
        if footer:
            footer_text = footer.get_text()
            # Look for "Ltd", "Inc", "LLC", etc.
            if any(suffix in footer_text for suffix in ['Ltd', 'Inc', 'LLC', 'Pty', 'GmbH']):
                return footer_text.strip()[:200]

        return ''

    def extract_industry(self, soup) -> str:
        """
        Extract industry from page content.
        Requires the industry keyword in the title, meta description, or og: tags
        (rather than anywhere in the page body) to avoid false positives where a
        vendor or publisher merely mentions the industry once.
        """
        industry_keywords = {
            'logistics': ['logistics', 'shipping', 'freight', 'transport', 'delivery'],
            'manufacturing': ['manufacturing', 'production', 'factory', 'industrial'],
            'technology': ['software', 'technology', 'saaS', 'IT services', 'startup'],
            'financial': ['bank', 'financial', 'investment', 'fintech', 'finance'],
            'healthcare': ['health', 'medical', 'hospital', 'pharmaceutical', 'clinic'],
            'retail': ['retail', 'ecommerce', 'store', 'shop', 'marketplace'],
        }

        # Build a focused text from title + meta description + og tags only.
        focused_parts = []
        title = soup.find('title')
        if title:
            focused_parts.append(title.get_text())
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            focused_parts.append(meta_desc['content'])
        og_desc = soup.find('meta', property='og:description')
        if og_desc and og_desc.get('content'):
            focused_parts.append(og_desc['content'])
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'):
            focused_parts.append(og_title['content'])

        focused_text = ' '.join(focused_parts).lower()

        for industry, keywords in industry_keywords.items():
            if any(keyword in focused_text for keyword in keywords):
                return industry

        return ''

    def extract_country(self, soup, url: str) -> str:
        """Extract country from URL or page content"""
        # Common Country Code TLDs
        cctld_map = {
            '.us': 'United States', '.uk': 'United Kingdom', '.co.uk': 'United Kingdom',
            '.ca': 'Canada', '.de': 'Germany', '.fr': 'France', '.au': 'Australia',
            '.ng': 'Nigeria', '.ke': 'Kenya', '.gh': 'Ghana', '.co.za': 'South Africa',
            '.in': 'India', '.sg': 'Singapore', '.ae': 'United Arab Emirates',
            '.nl': 'Netherlands', '.es': 'Spain', '.it': 'Italy', '.br': 'Brazil'
        }
        url_lower = url.lower()
        for tld, country in cctld_map.items():
            if tld in url_lower:
                return country

        # Try to extract from page content
        page_text = soup.get_text()
        major_countries = [
            'United States', 'United Kingdom', 'Canada', 'Germany', 'France',
            'Australia', 'South Africa', 'Nigeria', 'Kenya', 'Ghana', 'India',
            'Singapore', 'United Arab Emirates', 'Netherlands'
        ]
        for country in major_countries:
            if country in page_text:
                return country

        return ''

    def extract_city(self, soup) -> str:
        """Extract city from page content"""
        global_cities = [
            'New York', 'London', 'San Francisco', 'Los Angeles', 'Chicago',
            'Toronto', 'Berlin', 'Paris', 'Sydney', 'Singapore', 'Dubai',
            'Amsterdam', 'Lagos', 'Nairobi', 'Johannesburg', 'Cape Town',
            'Accra', 'Austin', 'Boston', 'Seattle', 'Atlanta'
        ]

        page_text = soup.get_text()

        for city in global_cities:
            if city in page_text:
                return city

        return ''

    def extract_description(self, soup) -> str:
        """Extract company description"""
        # Try meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()

        # Try og:description
        og_desc = soup.find('meta', property='og:description')
        if og_desc:
            return og_desc.get('content', '').strip()

        # Look for about section
        about_section = soup.find(['section', 'div'], string=re.compile('about', re.I))
        if about_section:
            return about_section.get_text().strip()[:500]

        return ''

    def extract_linkedin_url(self, soup) -> str:
        """Extract LinkedIn company URL"""
        # Look for LinkedIn link
        for link in soup.find_all('a', href=True):
            href = link['href']
            if 'linkedin.com/company' in href:
                return href

        return ''

    def extract_public_email(self, soup) -> str:
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            if href.lower().startswith('mailto:'):
                return href.split(':', 1)[1].split('?', 1)[0].strip()
        text = soup.get_text(' ', strip=True)
        matches = re.findall(r'(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+(?![\w.+-])', text)
        return matches[0] if matches else ''

    def extract_public_phone(self, soup) -> str:
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            if href.lower().startswith('tel:'):
                return href.split(':', 1)[1].strip()
        text = soup.get_text(' ', strip=True)
        matches = re.findall(r'(?<!\d)\+?\d[\d\s().-]{7,}\d(?!\d)', text)
        for match in matches:
            if len(re.sub(r'\D', '', match)) >= 9:
                return re.sub(r'\s+', ' ', match).strip()
        return ''