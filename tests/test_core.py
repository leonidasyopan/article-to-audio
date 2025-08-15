"""Tests for the core ArticleToAudioConverter class."""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
from pathlib import Path

from article_to_audio.core import ArticleToAudioConverter


class TestArticleToAudioConverter(unittest.TestCase):
    """Test cases for ArticleToAudioConverter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.converter = ArticleToAudioConverter(
            output_dir=self.temp_dir,
            language='en'
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """Test converter initialization."""
        self.assertEqual(self.converter.converter.language, 'en')
        self.assertTrue(Path(self.temp_dir).exists())
    
    @patch('article_to_audio.fetcher.ArticleFetcher.fetch_article')
    @patch('article_to_audio.extractor.TextExtractor.extract_text')
    @patch('article_to_audio.converter.AudioConverter.convert_to_audio')
    def test_convert_article_success(self, mock_convert, mock_extract, mock_fetch):
        """Test successful article conversion."""
        # Mock responses
        mock_fetch.return_value = '<html><body><p>Test article content</p></body></html>'
        mock_extract.return_value = {
            'text': 'Test article content',
            'metadata': {'title': 'Test Article', 'author': 'Test Author'},
            'word_count': 3,
            'char_count': 20,
            'blocks_count': 1
        }
        mock_convert.return_value = {
            'success': True,
            'output_path': str(Path(self.temp_dir) / 'test.mp3'),
            'file_size_bytes': 1024,
            'estimated_duration': 5.0,
            'language': 'en',
            'character_count': 20,
            'word_count': 3
        }
        
        # Test conversion
        result = self.converter.convert_article('https://example.com/test')
        
        # Verify result
        self.assertTrue(result['success'])
        self.assertEqual(result['title'], 'Test Article')
        self.assertEqual(result['author'], 'Test Author')
        self.assertEqual(result['word_count'], 3)
        
        # Verify mocks were called
        mock_fetch.assert_called_once_with('https://example.com/test')
        mock_extract.assert_called_once()
        mock_convert.assert_called_once()
    
    @patch('article_to_audio.fetcher.ArticleFetcher.fetch_article')
    def test_convert_article_fetch_failure(self, mock_fetch):
        """Test article conversion with fetch failure."""
        mock_fetch.side_effect = Exception("Network error")
        
        result = self.converter.convert_article('https://example.com/test')
        
        self.assertFalse(result['success'])
        self.assertIn('Network error', result['error'])
    
    def test_get_supported_languages(self):
        """Test getting supported languages."""
        languages = self.converter.get_supported_languages()
        
        self.assertIsInstance(languages, dict)
        self.assertIn('en', languages)
        self.assertIn('es', languages)
        self.assertEqual(languages['en'], 'English')
    
    def test_set_language_valid(self):
        """Test setting a valid language."""
        result = self.converter.set_language('es')
        
        self.assertTrue(result)
        self.assertEqual(self.converter.converter.language, 'es')
    
    def test_set_language_invalid(self):
        """Test setting an invalid language."""
        result = self.converter.set_language('invalid')
        
        self.assertFalse(result)
        self.assertEqual(self.converter.converter.language, 'en')  # Should remain unchanged


if __name__ == '__main__':
    unittest.main()
