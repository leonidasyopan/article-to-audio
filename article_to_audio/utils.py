"""Utility functions for the Article-to-Audio Converter."""

import logging
import sys
from typing import Any

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False


def setup_colored_logging():
    """Setup colored logging output."""
    if not COLORS_AVAILABLE:
        return
    
    class ColoredFormatter(logging.Formatter):
        """Custom formatter with colors."""
        
        COLORS = {
            'DEBUG': Fore.CYAN,
            'INFO': Fore.GREEN,
            'WARNING': Fore.YELLOW,
            'ERROR': Fore.RED,
            'CRITICAL': Fore.MAGENTA + Style.BRIGHT,
        }
        
        def format(self, record):
            if record.levelname in self.COLORS:
                record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{Style.RESET_ALL}"
            return super().format(record)
    
    # Apply colored formatter to console handler
    logger = logging.getLogger()
    for handler in logger.handlers:
        if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stderr:
            handler.setFormatter(ColoredFormatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            ))


def print_banner():
    """Print application banner."""
    banner = """
🗣️  Article-to-Audio Converter v1.0.0
=====================================
Convert any online article into narrated MP3 audio files
    """
    print(banner)


def print_success(message: str):
    """Print success message with color."""
    if COLORS_AVAILABLE:
        print(f"{Fore.GREEN}{message}{Style.RESET_ALL}")
    else:
        print(message)


def print_error(message: str):
    """Print error message with color."""
    if COLORS_AVAILABLE:
        print(f"{Fore.RED}{message}{Style.RESET_ALL}", file=sys.stderr)
    else:
        print(message, file=sys.stderr)


def print_info(message: str):
    """Print info message with color."""
    if COLORS_AVAILABLE:
        print(f"{Fore.CYAN}{message}{Style.RESET_ALL}")
    else:
        print(message)


def print_warning(message: str):
    """Print warning message with color."""
    if COLORS_AVAILABLE:
        print(f"{Fore.YELLOW}{message}{Style.RESET_ALL}")
    else:
        print(message)


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human-readable format.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def format_file_size(bytes_size: int) -> str:
    """Format file size in bytes to human-readable format.
    
    Args:
        bytes_size: Size in bytes
        
    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f} TB"


def validate_url_basic(url: str) -> bool:
    """Basic URL validation.
    
    Args:
        url: URL to validate
        
    Returns:
        True if URL looks valid, False otherwise
    """
    if not url or not isinstance(url, str):
        return False
    
    url = url.strip()
    return url.startswith(('http://', 'https://')) and len(url) > 10


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to specified length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add when truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix
