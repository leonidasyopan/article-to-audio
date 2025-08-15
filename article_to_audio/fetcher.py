"""Article fetcher module for retrieving web content."""

import requests
from urllib.parse import urlparse
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class ArticleFetcher:
    """Handles fetching articles from URLs with error handling and validation."""
    
    def __init__(self, timeout: int = 30, max_retries: int = 3):
        """Initialize the ArticleFetcher.
        
        Args:
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def validate_url(self, url: str) -> bool:
        """Validate if the URL is properly formatted and accessible.
        
        Args:
            url: The URL to validate
            
        Returns:
            True if URL is valid, False otherwise
        """
        try:
            parsed = urlparse(url)
            return all([parsed.scheme in ('http', 'https'), parsed.netloc])
        except Exception as e:
            logger.error(f"URL validation failed: {e}")
            return False
    
    def fetch_article(self, url: str) -> Optional[str]:
        """Fetch article content from the given URL.
        
        Args:
            url: The URL of the article to fetch
            
        Returns:
            HTML content as string if successful, None otherwise
            
        Raises:
            ValueError: If URL is invalid
            requests.RequestException: If fetching fails after retries
        """
        if not self.validate_url(url):
            raise ValueError(f"Invalid URL: {url}")
        
        logger.info(f"Fetching article from: {url}")
        
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                # Check if content is HTML
                content_type = response.headers.get('content-type', '').lower()
                if 'html' not in content_type:
                    logger.warning(f"Content may not be HTML: {content_type}")
                
                logger.info(f"Successfully fetched article ({len(response.text)} characters)")
                return response.text
                
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout on attempt {attempt + 1}/{self.max_retries}")
            except requests.exceptions.ConnectionError:
                logger.warning(f"Connection error on attempt {attempt + 1}/{self.max_retries}")
            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP error {e.response.status_code}: {e}")
                if e.response.status_code in (404, 403, 401):
                    # Don't retry for these errors
                    break
            except Exception as e:
                logger.error(f"Unexpected error on attempt {attempt + 1}/{self.max_retries}: {e}")
            
            if attempt < self.max_retries - 1:
                logger.info(f"Retrying in 2 seconds...")
                import time
                time.sleep(2)
        
        raise requests.RequestException(f"Failed to fetch article after {self.max_retries} attempts")
    
    def get_url_info(self, url: str) -> Dict[str, Any]:
        """Get basic information about the URL.
        
        Args:
            url: The URL to analyze
            
        Returns:
            Dictionary with URL information
        """
        parsed = urlparse(url)
        return {
            'domain': parsed.netloc,
            'path': parsed.path,
            'scheme': parsed.scheme,
            'full_url': url
        }
