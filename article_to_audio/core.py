"""Core module that orchestrates the article-to-audio conversion process."""

import logging
from typing import Dict, Any, Optional
from pathlib import Path

from .fetcher import ArticleFetcher
from .extractor import TextExtractor
from .converter import AudioConverter
from .file_manager import FileManager

logger = logging.getLogger(__name__)


class ArticleToAudioConverter:
    """Main class that orchestrates the article-to-audio conversion process."""
    
    def __init__(self, 
                 output_dir: str = "audio_files",
                 language: str = "en",
                 timeout: int = 30,
                 create_subdirs: bool = True):
        """Initialize the ArticleToAudioConverter.
        
        Args:
            output_dir: Directory to save audio files
            language: Language code for TTS
            timeout: Request timeout in seconds
            create_subdirs: Whether to create date-based subdirectories
        """
        self.fetcher = ArticleFetcher(timeout=timeout)
        self.extractor = TextExtractor()
        self.converter = AudioConverter(language=language)
        self.file_manager = FileManager(output_dir=output_dir, create_subdirs=create_subdirs)
        
        # Setup logging
        self.setup_logging()
    
    def setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler(
                    self.file_manager.output_dir / 'conversion.log',
                    encoding='utf-8'
                )
            ]
        )
    
    def convert_article(self, url: str, custom_filename: Optional[str] = None) -> Dict[str, Any]:
        """Convert an article from URL to audio file.
        
        Args:
            url: URL of the article to convert
            custom_filename: Optional custom filename (without extension)
            
        Returns:
            Dictionary with conversion results
            
        Raises:
            Exception: If any step of the conversion fails
        """
        logger.info(f"Starting conversion for: {url}")
        
        try:
            # Step 1: Fetch article
            logger.info("🔄 Fetching the webpage...")
            html_content = self.fetcher.fetch_article(url)
            
            # Step 2: Extract text
            logger.info("🧠 Parsing and extracting content...")
            extraction_result = self.extractor.extract_text(html_content)
            text = extraction_result['text']
            metadata = extraction_result['metadata']
            
            logger.info(f"✅ Extracted {extraction_result['word_count']} words from {extraction_result['blocks_count']} text blocks")
            
            # Step 3: Generate filename
            if custom_filename:
                filename_base = self.file_manager.sanitize_filename(custom_filename)
            else:
                filename_base = self.file_manager.generate_filename_from_url(
                    url, metadata.get('title')
                )
            
            output_path = self.file_manager.get_unique_filepath(filename_base)
            
            # Step 4: Convert to audio
            logger.info("🎤 Converting text to speech...")
            conversion_result = self.converter.convert_to_audio(text, str(output_path))
            
            # Step 5: Save metadata
            combined_metadata = {
                **metadata,
                **extraction_result,
                **conversion_result,
                'source_url': url
            }
            
            self.file_manager.save_metadata(url, output_path, combined_metadata)
            
            # Prepare final result
            result = {
                'success': True,
                'output_file': str(output_path),
                'url': url,
                'title': metadata.get('title', 'Untitled'),
                'author': metadata.get('author', 'Unknown'),
                'word_count': extraction_result['word_count'],
                'character_count': extraction_result['char_count'],
                'estimated_duration': conversion_result['estimated_duration'],
                'file_size_bytes': conversion_result['file_size_bytes'],
                'language': self.converter.language
            }
            
            logger.info("✅ Conversion completed successfully!")
            logger.info(f"📁 Output file: {output_path}")
            logger.info(f"📊 Duration: ~{result['estimated_duration']:.1f} seconds")
            logger.info(f"💾 File size: {result['file_size_bytes'] / 1024:.1f} KB")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Conversion failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'url': url
            }
    
    def convert_multiple(self, urls: list, custom_filenames: Optional[list] = None) -> list:
        """Convert multiple articles to audio files.
        
        Args:
            urls: List of URLs to convert
            custom_filenames: Optional list of custom filenames
            
        Returns:
            List of conversion results
        """
        results = []
        total_urls = len(urls)
        
        logger.info(f"Starting batch conversion of {total_urls} articles")
        
        for i, url in enumerate(urls, 1):
            logger.info(f"Processing {i}/{total_urls}: {url}")
            
            custom_filename = None
            if custom_filenames and i <= len(custom_filenames):
                custom_filename = custom_filenames[i-1]
            
            result = self.convert_article(url, custom_filename)
            results.append(result)
            
            # Brief pause between conversions to be respectful to servers
            if i < total_urls:
                import time
                time.sleep(1)
        
        successful = sum(1 for r in results if r['success'])
        logger.info(f"Batch conversion complete: {successful}/{total_urls} successful")
        
        return results
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get supported languages for TTS.
        
        Returns:
            Dictionary of supported languages
        """
        return self.converter.get_supported_languages()
    
    def set_language(self, language: str) -> bool:
        """Set the TTS language.
        
        Args:
            language: Language code
            
        Returns:
            True if language is supported and set, False otherwise
        """
        if self.converter.validate_language(language):
            self.converter.language = language
            logger.info(f"Language set to: {self.converter.supported_languages[language]} ({language})")
            return True
        else:
            logger.error(f"Unsupported language: {language}")
            return False
    
    def test_services(self) -> Dict[str, bool]:
        """Test if all required services are accessible.
        
        Returns:
            Dictionary with service status
        """
        logger.info("Testing services...")
        
        results = {
            'internet_connection': False,
            'gtts_service': False
        }
        
        # Test internet connection
        try:
            import requests
            response = requests.get('https://www.google.com', timeout=5)
            results['internet_connection'] = response.status_code == 200
        except:
            pass
        
        # Test gTTS service
        results['gtts_service'] = self.converter.test_connection()
        
        logger.info(f"Service test results: {results}")
        return results
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get storage information.
        
        Returns:
            Storage statistics
        """
        return self.file_manager.get_storage_info()
    
    def get_conversion_history(self, limit: int = 10) -> list:
        """Get recent conversion history.
        
        Args:
            limit: Maximum number of entries
            
        Returns:
            List of recent conversions
        """
        return self.file_manager.get_conversion_history(limit)
    
    def cleanup_old_files(self, days_old: int = 30) -> int:
        """Clean up old audio files.
        
        Args:
            days_old: Files older than this many days will be deleted
            
        Returns:
            Number of files deleted
        """
        return self.file_manager.cleanup_old_files(days_old)
