"""Audio conversion module for text-to-speech functionality."""

from gtts import gTTS
import logging
from typing import Optional, Dict, Any
import tempfile
import os

logger = logging.getLogger(__name__)


class AudioConverter:
    """Converts text to speech using Google Text-to-Speech (gTTS)."""
    
    def __init__(self, language: str = 'en', slow: bool = False, tld: str = 'com'):
        """Initialize the AudioConverter.
        
        Args:
            language: Language code for TTS (e.g., 'en', 'es', 'fr')
            slow: Whether to use slow speech rate
            tld: Top-level domain for gTTS service
        """
        self.language = language
        self.slow = slow
        self.tld = tld
        self.supported_languages = {
            'en': 'English',
            'es': 'Spanish', 
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'ko': 'Korean',
            'zh': 'Chinese'
        }
    
    def validate_language(self, language: str) -> bool:
        """Validate if the language is supported.
        
        Args:
            language: Language code to validate
            
        Returns:
            True if language is supported, False otherwise
        """
        return language in self.supported_languages
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get dictionary of supported languages.
        
        Returns:
            Dictionary mapping language codes to language names
        """
        return self.supported_languages.copy()
    
    def estimate_duration(self, text: str, words_per_minute: int = 150) -> float:
        """Estimate audio duration based on text length.
        
        Args:
            text: Text to convert
            words_per_minute: Average speaking rate
            
        Returns:
            Estimated duration in seconds
        """
        word_count = len(text.split())
        duration_minutes = word_count / words_per_minute
        return duration_minutes * 60
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text for better TTS output.
        
        Args:
            text: Raw text to preprocess
            
        Returns:
            Preprocessed text
        """
        # Remove excessive whitespace
        import re
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Handle common abbreviations
        abbreviations = {
            'Dr.': 'Doctor',
            'Mr.': 'Mister',
            'Mrs.': 'Misses',
            'Ms.': 'Miss',
            'Prof.': 'Professor',
            'etc.': 'etcetera',
            'vs.': 'versus',
            'e.g.': 'for example',
            'i.e.': 'that is',
        }
        
        for abbrev, full in abbreviations.items():
            text = text.replace(abbrev, full)
        
        # Handle URLs (remove or replace with "link")
        text = re.sub(r'https?://[^\s]+', '[link]', text)
        
        # Handle email addresses
        text = re.sub(r'\S+@\S+\.\S+', '[email address]', text)
        
        return text
    
    def convert_to_audio(self, text: str, output_path: str) -> Dict[str, Any]:
        """Convert text to audio file.
        
        Args:
            text: Text to convert to speech
            output_path: Path where to save the audio file
            
        Returns:
            Dictionary with conversion results and metadata
            
        Raises:
            ValueError: If text is empty or language is unsupported
            Exception: If TTS conversion fails
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        if not self.validate_language(self.language):
            raise ValueError(f"Unsupported language: {self.language}")
        
        # Preprocess text
        processed_text = self.preprocess_text(text)
        
        logger.info(f"Converting {len(processed_text)} characters to speech...")
        logger.info(f"Language: {self.supported_languages[self.language]} ({self.language})")
        
        try:
            # Create TTS object
            tts = gTTS(
                text=processed_text,
                lang=self.language,
                slow=self.slow,
                tld=self.tld
            )
            
            # Save to temporary file first to validate
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                tts.save(temp_path)
                
                # Move to final location
                import shutil
                shutil.move(temp_path, output_path)
                
                # Get file size
                file_size = os.path.getsize(output_path)
                
                logger.info(f"Audio conversion successful: {output_path}")
                logger.info(f"File size: {file_size / 1024:.1f} KB")
                
                return {
                    'success': True,
                    'output_path': output_path,
                    'file_size_bytes': file_size,
                    'estimated_duration': self.estimate_duration(processed_text),
                    'language': self.language,
                    'character_count': len(processed_text),
                    'word_count': len(processed_text.split())
                }
                
            except Exception as e:
                # Clean up temp file if it exists
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                raise e
            
        except Exception as e:
            logger.error(f"TTS conversion failed: {e}")
            raise Exception(f"Failed to convert text to speech: {e}")
    
    def test_connection(self) -> bool:
        """Test if gTTS service is accessible.
        
        Returns:
            True if service is accessible, False otherwise
        """
        try:
            test_tts = gTTS(text="test", lang=self.language, tld=self.tld)
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=True) as temp_file:
                test_tts.save(temp_file.name)
            return True
        except Exception as e:
            logger.warning(f"gTTS service test failed: {e}")
            return False
