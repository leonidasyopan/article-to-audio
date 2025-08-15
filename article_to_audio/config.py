"""Configuration management for Article-to-Audio Converter."""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class Config:
    """Configuration manager for the application."""
    
    DEFAULT_CONFIG = {
        'language': 'en',
        'output_dir': 'audio_files',
        'create_subdirs': True,
        'timeout': 30,
        'max_retries': 3,
        'min_text_length': 50,
        'max_text_length': 500000,
        'slow_speech': False,
        'tld': 'com',
        'log_level': 'INFO',
        'cleanup_days': 30
    }
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize configuration manager.
        
        Args:
            config_file: Path to configuration file
        """
        self.config_file = config_file or self._get_default_config_path()
        self.config = self.DEFAULT_CONFIG.copy()
        self.load_config()
    
    def _get_default_config_path(self) -> str:
        """Get default configuration file path."""
        # Use user's home directory for config
        home_dir = Path.home()
        config_dir = home_dir / '.article-to-audio'
        config_dir.mkdir(exist_ok=True)
        return str(config_dir / 'config.json')
    
    def load_config(self) -> None:
        """Load configuration from file."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    self.config.update(user_config)
                logger.info(f"Configuration loaded from {self.config_file}")
            else:
                logger.info("Using default configuration")
        except Exception as e:
            logger.warning(f"Failed to load config from {self.config_file}: {e}")
            logger.info("Using default configuration")
    
    def save_config(self) -> None:
        """Save current configuration to file."""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            logger.error(f"Failed to save config to {self.config_file}: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value.
        
        Args:
            key: Configuration key
            value: Configuration value
        """
        self.config[key] = value
    
    def update(self, updates: Dict[str, Any]) -> None:
        """Update multiple configuration values.
        
        Args:
            updates: Dictionary of key-value pairs to update
        """
        self.config.update(updates)
    
    def reset_to_defaults(self) -> None:
        """Reset configuration to defaults."""
        self.config = self.DEFAULT_CONFIG.copy()
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values.
        
        Returns:
            Dictionary of all configuration values
        """
        return self.config.copy()
    
    def validate_config(self) -> bool:
        """Validate current configuration.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        try:
            # Validate language
            supported_languages = ['en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh']
            if self.config['language'] not in supported_languages:
                logger.error(f"Invalid language: {self.config['language']}")
                return False
            
            # Validate numeric values
            if not isinstance(self.config['timeout'], int) or self.config['timeout'] <= 0:
                logger.error(f"Invalid timeout: {self.config['timeout']}")
                return False
            
            if not isinstance(self.config['max_retries'], int) or self.config['max_retries'] <= 0:
                logger.error(f"Invalid max_retries: {self.config['max_retries']}")
                return False
            
            # Validate paths
            output_dir = Path(self.config['output_dir'])
            try:
                output_dir.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                logger.error(f"Invalid output_dir: {self.config['output_dir']} - {e}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            return False
