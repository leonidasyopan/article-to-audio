"""Article-to-Audio Converter Package.

A Python package to convert online articles into narrated MP3 audio files.
"""

__version__ = "1.0.0"
__author__ = "Article-to-Audio Team"
__email__ = "support@article-to-audio.com"

from .core import ArticleToAudioConverter
from .fetcher import ArticleFetcher
from .extractor import TextExtractor
from .converter import AudioConverter
from .file_manager import FileManager

__all__ = [
    "ArticleToAudioConverter",
    "ArticleFetcher", 
    "TextExtractor",
    "AudioConverter",
    "FileManager",
]
