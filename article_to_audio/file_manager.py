"""File management module for handling output files and directories."""

import os
import re
from pathlib import Path
from urllib.parse import urlparse
import logging
from typing import Optional, Dict, Any
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class FileManager:
    """Manages output files, directories, and metadata."""
    
    def __init__(self, output_dir: str = "audio_files", create_subdirs: bool = True):
        """Initialize the FileManager.
        
        Args:
            output_dir: Base directory for output files
            create_subdirs: Whether to create subdirectories by date
        """
        self.output_dir = Path(output_dir)
        self.create_subdirs = create_subdirs
        self.metadata_file = "conversion_history.json"
        
        # Ensure output directory exists
        self.ensure_output_dir()
    
    def ensure_output_dir(self) -> None:
        """Create output directory if it doesn't exist."""
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Output directory ready: {self.output_dir}")
        except Exception as e:
            logger.error(f"Failed to create output directory: {e}")
            raise
    
    def sanitize_filename(self, filename: str, max_length: int = 100) -> str:
        """Sanitize filename for filesystem compatibility.
        
        Args:
            filename: Raw filename
            max_length: Maximum filename length
            
        Returns:
            Sanitized filename
        """
        # Remove or replace invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filename = re.sub(r'[^\w\s\-_\.]', '_', filename)
        filename = re.sub(r'_+', '_', filename)
        filename = filename.strip('_. ')
        
        # Truncate if too long
        if len(filename) > max_length:
            name, ext = os.path.splitext(filename)
            filename = name[:max_length-len(ext)] + ext
        
        return filename or "untitled"
    
    def generate_filename_from_url(self, url: str, title: Optional[str] = None) -> str:
        """Generate a filename from URL and optional title.
        
        Args:
            url: Source URL
            title: Optional article title
            
        Returns:
            Generated filename without extension
        """
        if title:
            # Use title if available
            filename = self.sanitize_filename(title)
        else:
            # Generate from URL
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.replace('.', '_')
            path = re.sub(r'[^a-zA-Z0-9]', '_', parsed_url.path)
            filename = f"{domain}{path}".strip('_')
            filename = self.sanitize_filename(filename)
        
        # Ensure filename is not empty
        if not filename or filename == 'untitled':
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"article_{timestamp}"
        
        return filename
    
    def get_unique_filepath(self, base_filename: str, extension: str = ".mp3") -> Path:
        """Get a unique filepath, adding numbers if file exists.
        
        Args:
            base_filename: Base filename without extension
            extension: File extension
            
        Returns:
            Unique filepath
        """
        # Determine output directory
        if self.create_subdirs:
            date_dir = datetime.now().strftime("%Y-%m")
            output_dir = self.output_dir / date_dir
            output_dir.mkdir(parents=True, exist_ok=True)
        else:
            output_dir = self.output_dir
        
        # Generate unique filename
        filepath = output_dir / f"{base_filename}{extension}"
        counter = 1
        
        while filepath.exists():
            filepath = output_dir / f"{base_filename}_{counter}{extension}"
            counter += 1
        
        return filepath
    
    def save_metadata(self, url: str, filepath: Path, metadata: Dict[str, Any]) -> None:
        """Save conversion metadata to history file.
        
        Args:
            url: Source URL
            filepath: Output file path
            metadata: Conversion metadata
        """
        try:
            history_file = self.output_dir / self.metadata_file
            
            # Load existing history
            history = []
            if history_file.exists():
                try:
                    with open(history_file, 'r', encoding='utf-8') as f:
                        history = json.load(f)
                except json.JSONDecodeError:
                    logger.warning("Corrupted history file, starting fresh")
                    history = []
            
            # Add new entry
            entry = {
                'timestamp': datetime.now().isoformat(),
                'url': url,
                'output_file': str(filepath),
                'title': metadata.get('title', ''),
                'author': metadata.get('author', ''),
                'word_count': metadata.get('word_count', 0),
                'character_count': metadata.get('character_count', 0),
                'file_size_bytes': metadata.get('file_size_bytes', 0),
                'estimated_duration': metadata.get('estimated_duration', 0),
                'language': metadata.get('language', 'en')
            }
            
            history.append(entry)
            
            # Keep only last 100 entries
            history = history[-100:]
            
            # Save updated history
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Metadata saved to {history_file}")
            
        except Exception as e:
            logger.error(f"Failed to save metadata: {e}")
    
    def get_conversion_history(self, limit: int = 10) -> list:
        """Get recent conversion history.
        
        Args:
            limit: Maximum number of entries to return
            
        Returns:
            List of recent conversions
        """
        try:
            history_file = self.output_dir / self.metadata_file
            
            if not history_file.exists():
                return []
            
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
            
            return history[-limit:] if history else []
            
        except Exception as e:
            logger.error(f"Failed to read conversion history: {e}")
            return []
    
    def cleanup_old_files(self, days_old: int = 30) -> int:
        """Clean up old audio files.
        
        Args:
            days_old: Files older than this many days will be deleted
            
        Returns:
            Number of files deleted
        """
        try:
            import time
            cutoff_time = time.time() - (days_old * 24 * 60 * 60)
            deleted_count = 0
            
            for file_path in self.output_dir.rglob("*.mp3"):
                if file_path.stat().st_mtime < cutoff_time:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                        logger.info(f"Deleted old file: {file_path}")
                    except Exception as e:
                        logger.error(f"Failed to delete {file_path}: {e}")
            
            logger.info(f"Cleanup complete: {deleted_count} files deleted")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
            return 0
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get storage information for the output directory.
        
        Returns:
            Dictionary with storage statistics
        """
        try:
            total_size = 0
            file_count = 0
            
            for file_path in self.output_dir.rglob("*.mp3"):
                total_size += file_path.stat().st_size
                file_count += 1
            
            return {
                'total_files': file_count,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'output_directory': str(self.output_dir)
            }
            
        except Exception as e:
            logger.error(f"Failed to get storage info: {e}")
            return {
                'total_files': 0,
                'total_size_bytes': 0,
                'total_size_mb': 0,
                'output_directory': str(self.output_dir)
            }
