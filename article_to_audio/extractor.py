"""Text extraction module for parsing HTML content."""

from bs4 import BeautifulSoup
import re
import logging
from typing import List, Optional, Dict

logger = logging.getLogger(__name__)


class TextExtractor:
    """Extracts readable text from HTML content using semantic parsing."""
    
    def __init__(self, min_text_length: int = 50, max_text_length: int = 500000):
        """Initialize the TextExtractor.
        
        Args:
            min_text_length: Minimum length for text blocks to be included
            max_text_length: Maximum total text length to prevent memory issues
        """
        self.min_text_length = min_text_length
        self.max_text_length = max_text_length
        
        # Priority order for content extraction
        self.content_selectors = [
            'article',
            '[role="main"]',
            'main',
            '.content',
            '.article-content',
            '.post-content',
            '.entry-content',
            '#content',
            '.story-body',
            '.article-body'
        ]
        
        # Tags to extract text from
        self.text_tags = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'blockquote']
        
        # Tags to remove completely
        self.exclude_tags = [
            'script', 'style', 'nav', 'header', 'footer', 'aside',
            'advertisement', 'ads', 'social-share', 'comments',
            'related-articles', 'sidebar'
        ]
    
    def clean_html(self, html_content: str) -> BeautifulSoup:
        """Clean and parse HTML content.
        
        Args:
            html_content: Raw HTML content
            
        Returns:
            BeautifulSoup object with cleaned content
        """
        logger.info("Parsing HTML content...")
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove unwanted tags
        for tag_name in self.exclude_tags:
            for tag in soup.find_all(tag_name):
                tag.decompose()
        
        # Remove elements with unwanted classes/ids
        unwanted_patterns = [
            'ad', 'advertisement', 'social', 'share', 'comment',
            'sidebar', 'navigation', 'menu', 'footer', 'header'
        ]
        
        for pattern in unwanted_patterns:
            for element in soup.find_all(attrs={'class': re.compile(pattern, re.I)}):
                element.decompose()
            for element in soup.find_all(attrs={'id': re.compile(pattern, re.I)}):
                element.decompose()
        
        return soup
    
    def extract_main_content(self, soup: BeautifulSoup) -> Optional[BeautifulSoup]:
        """Extract the main content area from the page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            BeautifulSoup object containing main content, or None if not found
        """
        # Try to find main content using selectors in priority order
        for selector in self.content_selectors:
            content = soup.select_one(selector)
            if content:
                logger.info(f"Found main content using selector: {selector}")
                return content
        
        # Fallback: look for the largest text block
        logger.info("Using fallback method to find main content")
        body = soup.find('body')
        return body if body else soup
    
    def extract_text_blocks(self, content: BeautifulSoup) -> List[str]:
        """Extract text blocks from content.
        
        Args:
            content: BeautifulSoup object containing the content
            
        Returns:
            List of cleaned text blocks
        """
        text_blocks = []
        
        # Extract text from semantic tags
        for tag in content.find_all(self.text_tags):
            text = tag.get_text(strip=True, separator=' ')
            if text and len(text) >= self.min_text_length:
                # Clean up whitespace
                text = re.sub(r'\s+', ' ', text)
                text_blocks.append(text)
        
        # If no semantic tags found, try paragraphs and divs
        if not text_blocks:
            logger.warning("No semantic tags found, trying paragraphs and divs")
            for tag in content.find_all(['p', 'div']):
                text = tag.get_text(strip=True, separator=' ')
                if text and len(text) >= self.min_text_length:
                    text = re.sub(r'\s+', ' ', text)
                    text_blocks.append(text)
        
        return text_blocks
    
    def extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract article metadata.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dictionary containing metadata
        """
        metadata = {}
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag:
            metadata['title'] = title_tag.get_text(strip=True)
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            metadata['description'] = meta_desc.get('content', '')
        
        # Extract author
        author_meta = soup.find('meta', attrs={'name': 'author'})
        if author_meta:
            metadata['author'] = author_meta.get('content', '')
        
        # Try to find author in common locations
        if 'author' not in metadata:
            author_selectors = ['.author', '.byline', '[rel="author"]']
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    metadata['author'] = author_elem.get_text(strip=True)
                    break
        
        return metadata
    
    def extract_text(self, html_content: str) -> Dict[str, any]:
        """Extract readable text from HTML content.
        
        Args:
            html_content: Raw HTML content
            
        Returns:
            Dictionary containing extracted text and metadata
            
        Raises:
            ValueError: If no readable content is found
        """
        if not html_content or not html_content.strip():
            raise ValueError("Empty or invalid HTML content")
        
        # Clean and parse HTML
        soup = self.clean_html(html_content)
        
        # Extract metadata
        metadata = self.extract_metadata(soup)
        
        # Find main content
        main_content = self.extract_main_content(soup)
        if not main_content:
            raise ValueError("Could not identify main content area")
        
        # Extract text blocks
        text_blocks = self.extract_text_blocks(main_content)
        
        if not text_blocks:
            raise ValueError("No readable text content found")
        
        # Combine text blocks
        full_text = '\n\n'.join(text_blocks)
        
        # Truncate if too long
        if len(full_text) > self.max_text_length:
            logger.warning(f"Text truncated from {len(full_text)} to {self.max_text_length} characters")
            full_text = full_text[:self.max_text_length] + "..."
        
        logger.info(f"Extracted {len(full_text)} characters of text from {len(text_blocks)} blocks")
        
        return {
            'text': full_text,
            'metadata': metadata,
            'word_count': len(full_text.split()),
            'char_count': len(full_text),
            'blocks_count': len(text_blocks)
        }
