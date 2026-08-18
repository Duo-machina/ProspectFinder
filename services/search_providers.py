"""
Search provider implementations for company discovery.
Supports multiple search APIs (Tavily, Serper, Google, Bing, SerpAPI)
as well as 100% Free DuckDuckGo search (zero API key required)
with automatic fallback capabilities.
"""
import os
import logging
import requests
import urllib.parse
from abc import ABC, abstractmethod
from typing import List, Dict
from django.conf import settings

logger = logging.getLogger(__name__)


class SearchProvider(ABC):
    """Abstract base class for search providers"""
    
    @abstractmethod
    def search(self, query: str, limit: int = 10) -> List[Dict]:
        """Execute search and return results"""
        pass

    def is_configured(self) -> bool:
        """Check if provider has valid credentials configured"""
        return True


class DuckDuckGoProvider(SearchProvider):
    """Free search provider using DuckDuckGo with fallback to Lite DDG and Tavily API"""
    
    def __init__(self):
        self.base_url = 'https://html.duckduckgo.com/html/'
        self.lite_url = 'https://lite.duckduckgo.com/lite/'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Referer': 'https://html.duckduckgo.com/',
        }

    def is_configured(self) -> bool:
        return True

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        from bs4 import BeautifulSoup

        # 1. Try HTML DDG with full browser headers
        try:
            response = requests.post(self.base_url, data={'q': query}, headers=self.headers, timeout=3)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                for result in soup.find_all('div', class_='result'):
                    title_elem = result.find('a', class_='result__a')
                    snippet_elem = result.find('a', class_='result__snippet')

                    if title_elem:
                        url = title_elem.get('href', '')
                        if 'uddg=' in url:
                            parsed = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
                            if 'uddg' in parsed:
                                url = parsed['uddg'][0]

                        title_text = title_elem.get_text(strip=True)
                        snippet_text = snippet_elem.get_text(strip=True) if snippet_elem else ''

                        if url and not url.startswith('//duckduckgo.com'):
                            results.append({
                                'title': title_text,
                                'url': url,
                                'snippet': snippet_text,
                                'source': 'duckduckgo'
                            })

                        if len(results) >= limit:
                            break
                if results:
                    return results
        except Exception as e:
            logger.warning(f"DuckDuckGo html search failed: {e}")

        # 2. Try Lite DDG fallback
        try:
            headers_lite = self.headers.copy()
            headers_lite['Referer'] = 'https://lite.duckduckgo.com/'
            response = requests.post(self.lite_url, data={'q': query}, headers=headers_lite, timeout=3)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                for a_tag in soup.find_all('a', class_='result-link'):
                    url = a_tag.get('href', '')
                    title = a_tag.get_text(strip=True)
                    if url and not url.startswith('//duckduckgo.com'):
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': '',
                            'source': 'duckduckgo-lite'
                        })
                    if len(results) >= limit:
                        break
                if results:
                    return results
        except Exception as e:
            logger.warning(f"DuckDuckGo lite search failed: {e}")

        # 3. Fallback to Tavily API if configured
        tavily = TavilyProvider()
        if tavily.is_configured():
            logger.info("DuckDuckGo direct scraping blocked. Falling back to Tavily API...")
            return tavily.search(query, limit=limit)

        return []


class TavilyProvider(SearchProvider):
    """Tavily search provider"""
    
    def __init__(self):
        self.api_key = os.environ.get('TAVILY_API_KEY', getattr(settings, 'TAVILY_API_KEY', ''))
        self.base_url = 'https://api.tavily.com/search'
    
    def is_configured(self) -> bool:
        return bool(self.api_key and not self.api_key.startswith('tvly-your-'))

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        if not self.api_key:
            raise ValueError("TAVILY_API_KEY not configured")
        
        payload = {
            'api_key': self.api_key,
            'query': query,
            'max_results': limit,
            'search_depth': 'basic'
        }
        
        response = requests.post(self.base_url, json=payload, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get('results', []):
            results.append({
                'title': item.get('title', ''),
                'url': item.get('url', ''),
                'snippet': item.get('content', ''),
                'source': 'tavily',
                'published_date': item.get('published_date')
            })
        
        return results


class SerperProvider(SearchProvider):
    """Serper.dev search provider"""
    
    def __init__(self):
        self.api_key = os.environ.get('SERPER_API_KEY', getattr(settings, 'SERPER_API_KEY', ''))
        self.base_url = 'https://google.serper.dev/search'
    
    def is_configured(self) -> bool:
        return bool(self.api_key and not self.api_key.startswith('your-'))

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        if not self.api_key:
            raise ValueError("SERPER_API_KEY not configured")
        
        headers = {
            'X-API-KEY': self.api_key,
            'Content-Type': 'application/json'
        }
        
        payload = {
            'q': query,
            'num': limit
        }
        
        response = requests.post(self.base_url, headers=headers, json=payload, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get('organic', []):
            results.append({
                'title': item.get('title', ''),
                'url': item.get('link', ''),
                'snippet': item.get('snippet', ''),
                'source': 'serper'
            })
        
        return results


class GoogleProvider(SearchProvider):
    """Google Custom Search JSON API provider"""
    
    def __init__(self):
        self.api_key = os.environ.get('GOOGLE_SEARCH_API_KEY', getattr(settings, 'GOOGLE_SEARCH_API_KEY', ''))
        self.cx = os.environ.get('GOOGLE_SEARCH_CX', getattr(settings, 'GOOGLE_SEARCH_CX', ''))
        self.base_url = 'https://www.googleapis.com/customsearch/v1'
    
    def is_configured(self) -> bool:
        return bool(self.api_key and self.cx)

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        if not self.is_configured():
            raise ValueError("GOOGLE_SEARCH_API_KEY or GOOGLE_SEARCH_CX not configured")
        
        params = {
            'key': self.api_key,
            'cx': self.cx,
            'q': query,
            'num': min(limit, 10)
        }
        
        response = requests.get(self.base_url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get('items', []):
            results.append({
                'title': item.get('title', ''),
                'url': item.get('link', ''),
                'snippet': item.get('snippet', ''),
                'source': 'google'
            })
        
        return results


class BingProvider(SearchProvider):
    """Bing Web Search API v7 provider"""
    
    def __init__(self):
        self.api_key = os.environ.get('BING_SEARCH_API_KEY', getattr(settings, 'BING_SEARCH_API_KEY', ''))
        self.base_url = 'https://api.bing.microsoft.com/v7.0/search'
    
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        if not self.api_key:
            raise ValueError("BING_SEARCH_API_KEY not configured")
        
        headers = {'Ocp-Apim-Subscription-Key': self.api_key}
        params = {'q': query, 'count': limit}
        
        response = requests.get(self.base_url, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get('webPages', {}).get('value', []):
            results.append({
                'title': item.get('name', ''),
                'url': item.get('url', ''),
                'snippet': item.get('snippet', ''),
                'source': 'bing'
            })
        
        return results


class SerpApiProvider(SearchProvider):
    """SerpAPI provider"""
    
    def __init__(self):
        self.api_key = os.environ.get('SERPAPI_API_KEY', getattr(settings, 'SERPAPI_API_KEY', ''))
        self.base_url = 'https://serpapi.com/search.json'
    
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        if not self.api_key:
            raise ValueError("SERPAPI_API_KEY not configured")
        
        params = {
            'api_key': self.api_key,
            'engine': 'google',
            'q': query,
            'num': limit
        }
        
        response = requests.get(self.base_url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get('organic_results', []):
            results.append({
                'title': item.get('title', ''),
                'url': item.get('link', ''),
                'snippet': item.get('snippet', ''),
                'source': 'serpapi'
            })
        
        return results


class AutoFallbackProvider(SearchProvider):
    """
    Automatic fallback provider that tries configured search APIs in priority order.
    Falls back to DuckDuckGo (Free) if no API key is provided or all API-based searches fail.
    """
    
    def __init__(self):
        self.providers = [
            ('tavily', TavilyProvider()),
            ('serper', SerperProvider()),
            ('google', GoogleProvider()),
            ('bing', BingProvider()),
            ('serpapi', SerpApiProvider()),
            ('duckduckgo', DuckDuckGoProvider()),  # Always available free fallback!
        ]
    
    def search(self, query: str, limit: int = 10) -> List[Dict]:
        errors = []
        for name, provider in self.providers:
            if provider.is_configured():
                try:
                    logger.info(f"Attempting search via {name} provider...")
                    results = provider.search(query, limit=limit)
                    if results:
                        return results
                except Exception as e:
                    logger.warning(f"Provider {name} failed: {str(e)}")
                    errors.append(f"{name}: {str(e)}")
        
        # Last resort: DuckDuckGo free search
        return DuckDuckGoProvider().search(query, limit=limit)


class SearchProviderFactory:
    """Factory for creating search provider instances"""
    
    @staticmethod
    def get_provider(provider_name: str = 'auto') -> SearchProvider:
        providers = {
            'duckduckgo': DuckDuckGoProvider,
            'ddg': DuckDuckGoProvider,
            'free': DuckDuckGoProvider,
            'tavily': TavilyProvider,
            'serper': SerperProvider,
            'google': GoogleProvider,
            'bing': BingProvider,
            'serpapi': SerpApiProvider,
            'auto': AutoFallbackProvider,
        }
        
        name = (provider_name or 'auto').lower()
        provider_class = providers.get(name)
        
        if not provider_class:
            logger.warning(f"Unknown provider '{provider_name}'. Falling back to AutoFallbackProvider.")
            return AutoFallbackProvider()
        
        return provider_class()
