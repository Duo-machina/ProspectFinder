"""
Website crawler service for extracting structured data from company websites.
"""
import json
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from typing import Dict, List
import re


class WebsiteCrawler:
    """Crawl and extract data from company websites"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def crawl_website(self, base_url: str) -> Dict:
        """
        Crawl a website and extract structured data.
        Focuses on key pages: homepage, about, services, careers, contact.
        """
        try:
            if not base_url.startswith('http'):
                base_url = 'https://' + base_url
            
            crawled_data = {
                'homepage': {},
                'about': {},
                'services': {},
                'careers': {},
                'contact': {},
                'blog': {},
                'news': {},
                'pages_crawled': 0,
                'pages_analyzed': 0
            }
            
            # Crawl homepage
            homepage_data = self.crawl_page(base_url)
            if homepage_data:
                crawled_data['homepage'] = homepage_data
                crawled_data['pages_crawled'] += 1
                crawled_data['pages_analyzed'] += 1
            
            # Crawl key pages
            key_pages = self.find_key_pages(base_url, homepage_data)
            
            for page_type, page_url in key_pages.items():
                if page_url:
                    page_data = self.crawl_page(page_url)
                    if page_data:
                        crawled_data[page_type] = page_data
                        crawled_data['pages_crawled'] += 1
                        crawled_data['pages_analyzed'] += 1
            
            return crawled_data
            
        except Exception as e:
            print(f"Error crawling {base_url}: {str(e)}")
            return {'error': str(e)}
    
    def crawl_page(self, url: str) -> Dict:
        """Crawl a single page and extract data"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            metadata = self.extract_metadata(soup)
            people = self.extract_people(soup)
            email = self.extract_public_email(soup)
            phone = self.extract_public_phone(soup)

            return {
                'url': url,
                'title': self.extract_title(soup),
                'description': self.extract_description(soup),
                'headings': self.extract_headings(soup),
                'content': self.extract_main_content(soup),
                'links': self.extract_links(soup, url),
                'metadata': metadata,
                # Only capture contact details explicitly published on the site.
                'email': email,
                'phone': phone,
                'people': people,
            }
            
        except Exception as e:
            print(f"Error crawling page {url}: {str(e)}")
            return {}
    
    def find_key_pages(self, base_url: str, homepage_data: Dict) -> Dict:
        """Find URLs for key pages from homepage"""
        key_pages = {
            'about': None,
            'services': None,
            'careers': None,
            'contact': None,
            'blog': None,
            'news': None
        }
        
        if not homepage_data:
            return key_pages
        
        links = homepage_data.get('links', [])
        
        for link in links:
            url = link.get('url', '').lower()
            text = link.get('text', '').lower()
            
            # Match key pages
            if 'about' in url or 'about' in text:
                key_pages['about'] = urljoin(base_url, url)
            elif 'service' in url or 'service' in text:
                key_pages['services'] = urljoin(base_url, url)
            elif 'career' in url or 'job' in url or 'work' in text:
                key_pages['careers'] = urljoin(base_url, url)
            elif 'contact' in url or 'contact' in text:
                key_pages['contact'] = urljoin(base_url, url)
            elif 'blog' in url or 'blog' in text:
                key_pages['blog'] = urljoin(base_url, url)
            elif 'news' in url or 'news' in text:
                key_pages['news'] = urljoin(base_url, url)
        
        return key_pages
    
    def extract_title(self, soup) -> str:
        """Extract page title"""
        title = soup.find('title')
        return title.get_text().strip() if title else ''
    
    def extract_description(self, soup) -> str:
        """Extract page description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()
        return ''
    
    def extract_headings(self, soup) -> List[str]:
        """Extract page headings"""
        headings = []
        for heading in soup.find_all(['h1', 'h2', 'h3']):
            headings.append(heading.get_text().strip())
        return headings
    
    def extract_main_content(self, soup) -> str:
        """Extract main content from page"""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text from main content areas
        main_content = soup.find('main') or soup.find('div', class_=re.compile('content|main', re.I))
        
        if main_content:
            return main_content.get_text(separator=' ', strip=True)[:2000]
        
        # Fallback to body
        return soup.body.get_text(separator=' ', strip=True)[:2000] if soup.body else ''
    
    def extract_links(self, soup, base_url: str) -> List[Dict]:
        """Extract internal links from page"""
        links = []
        base_domain = urlparse(base_url).netloc
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text().strip()
            
            # Only include internal links
            if href and not href.startswith('#') and not href.startswith('javascript:'):
                full_url = urljoin(base_url, href)
                if urlparse(full_url).netloc == base_domain:
                    links.append({
                        'url': full_url,
                        'text': text
                    })
        
        return links[:50]  # Limit to 50 links
    
    def extract_metadata(self, soup) -> Dict:
        """Extract page metadata"""
        metadata = {}
        
        # Open Graph tags
        for meta in soup.find_all('meta', property=True):
            if meta['property'].startswith('og:'):
                metadata[meta['property']] = meta.get('content', '')
        
        # Twitter Card tags
        for meta in soup.find_all('meta', attrs={'name': True}):
            if meta['name'].startswith('twitter:'):
                metadata[meta['name']] = meta.get('content', '')
        
        return metadata

    def extract_public_email(self, soup) -> str:
        """Return the first public business email found on a crawled page."""
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            if href.lower().startswith('mailto:'):
                return href.split(':', 1)[1].split('?', 1)[0].strip()

        text = soup.get_text(' ', strip=True)
        matches = re.findall(r'(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+(?![\w.+-])', text)
        return matches[0] if matches else ''

    def extract_public_phone(self, soup) -> str:
        """Return a published telephone link, if present."""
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

    def extract_people(self, soup) -> List[Dict]:
        """Extract people explicitly published as JSON-LD on the website."""
        people = []
        scripts = soup.find_all('script', type='application/ld+json')
        for script in scripts:
            try:
                payload = json.loads(script.string or script.get_text())
            except (TypeError, ValueError, json.JSONDecodeError):
                continue

            objects = payload if isinstance(payload, list) else [payload]
            expanded = []
            for item in objects:
                if isinstance(item, dict) and isinstance(item.get('@graph'), list):
                    expanded.extend(item['@graph'])
                else:
                    expanded.append(item)

            for item in expanded:
                if not isinstance(item, dict):
                    continue
                item_type = item.get('@type', '')
                types = item_type if isinstance(item_type, list) else [item_type]
                if 'Person' not in types or not item.get('name'):
                    continue
                name = ' '.join(str(item['name']).split())
                parts = name.split(' ', 1)
                people.append({
                    'first_name': parts[0][:100],
                    'last_name': parts[1][:100] if len(parts) > 1 else '',
                    'job_title': str(item.get('jobTitle', ''))[:200],
                    'email': str(item.get('email', '')).replace('mailto:', '')[:254],
                    'phone': str(item.get('telephone', ''))[:50],
                    'linkedin_url': next((
                        str(link) for link in item.get('sameAs', [])
                        if 'linkedin.com' in str(link).lower()
                    ), '') if isinstance(item.get('sameAs', []), list) else '',
                })
        return people[:20]
