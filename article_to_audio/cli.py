"""Command-line interface for the Article-to-Audio Converter."""

import argparse
import sys
import json
from pathlib import Path
from typing import List, Optional
import logging

from .core import ArticleToAudioConverter
from .utils import setup_colored_logging, print_banner, print_success, print_error, print_info

logger = logging.getLogger(__name__)


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        description="Convert online articles to MP3 audio files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  article-to-audio https://example.com/article
  article-to-audio -u https://example.com/article -o my_audio
  article-to-audio -f urls.txt --language es
  article-to-audio --gui
  article-to-audio --test-services
        """
    )
    
    # Main options
    parser.add_argument(
        'url',
        nargs='?',
        help='URL of the article to convert'
    )
    
    parser.add_argument(
        '-u', '--url',
        dest='url_flag',
        help='URL of the article to convert (alternative to positional argument)'
    )
    
    parser.add_argument(
        '-f', '--file',
        help='File containing URLs (one per line)'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Custom output filename (without extension)'
    )
    
    parser.add_argument(
        '--output-dir',
        default='audio_files',
        help='Output directory for audio files (default: audio_files)'
    )
    
    parser.add_argument(
        '-l', '--language',
        default='en',
        help='Language for text-to-speech (default: en)'
    )
    
    parser.add_argument(
        '--no-subdirs',
        action='store_true',
        help='Do not create date-based subdirectories'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='Request timeout in seconds (default: 30)'
    )
    
    # Utility options
    parser.add_argument(
        '--gui',
        action='store_true',
        help='Launch graphical user interface'
    )
    
    parser.add_argument(
        '--test-services',
        action='store_true',
        help='Test if required services are accessible'
    )
    
    parser.add_argument(
        '--list-languages',
        action='store_true',
        help='List supported languages'
    )
    
    parser.add_argument(
        '--history',
        type=int,
        metavar='N',
        help='Show last N conversions from history'
    )
    
    parser.add_argument(
        '--storage-info',
        action='store_true',
        help='Show storage information'
    )
    
    parser.add_argument(
        '--cleanup',
        type=int,
        metavar='DAYS',
        help='Clean up audio files older than DAYS days'
    )
    
    # Logging options
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress non-error output'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='Article-to-Audio Converter 1.0.0'
    )
    
    return parser


def read_urls_from_file(file_path: str) -> List[str]:
    """Read URLs from a text file.
    
    Args:
        file_path: Path to the file containing URLs
        
    Returns:
        List of URLs
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is empty or contains no valid URLs
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        if not urls:
            raise ValueError(f"No URLs found in {file_path}")
        
        return urls
        
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")


def handle_single_conversion(converter: ArticleToAudioConverter, 
                           url: str, 
                           output_filename: Optional[str] = None) -> bool:
    """Handle conversion of a single URL.
    
    Args:
        converter: ArticleToAudioConverter instance
        url: URL to convert
        output_filename: Optional custom filename
        
    Returns:
        True if successful, False otherwise
    """
    try:
        result = converter.convert_article(url, output_filename)
        
        if result['success']:
            print_success("✅ Conversion completed successfully!")
            print_info(f"📁 Output file: {result['output_file']}")
            print_info(f"📖 Title: {result['title']}")
            if result['author']:
                print_info(f"✍️  Author: {result['author']}")
            print_info(f"📊 Words: {result['word_count']}, Duration: ~{result['estimated_duration']:.1f}s")
            print_info(f"💾 File size: {result['file_size_bytes'] / 1024:.1f} KB")
            return True
        else:
            print_error(f"❌ Conversion failed: {result['error']}")
            return False
            
    except KeyboardInterrupt:
        print_error("\n⏹️  Conversion interrupted by user")
        return False
    except Exception as e:
        print_error(f"❌ Unexpected error: {e}")
        return False


def handle_batch_conversion(converter: ArticleToAudioConverter, 
                          urls: List[str]) -> bool:
    """Handle batch conversion of multiple URLs.
    
    Args:
        converter: ArticleToAudioConverter instance
        urls: List of URLs to convert
        
    Returns:
        True if all conversions successful, False otherwise
    """
    try:
        print_info(f"🔄 Starting batch conversion of {len(urls)} articles...")
        results = converter.convert_multiple(urls)
        
        successful = sum(1 for r in results if r['success'])
        failed = len(results) - successful
        
        print_info(f"\n📊 Batch conversion results:")
        print_info(f"✅ Successful: {successful}")
        if failed > 0:
            print_error(f"❌ Failed: {failed}")
            
            # Show failed URLs
            print_error("\nFailed conversions:")
            for result in results:
                if not result['success']:
                    print_error(f"  • {result['url']}: {result['error']}")
        
        return failed == 0
        
    except KeyboardInterrupt:
        print_error("\n⏹️  Batch conversion interrupted by user")
        return False
    except Exception as e:
        print_error(f"❌ Batch conversion error: {e}")
        return False


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Setup logging
    if args.quiet:
        logging.getLogger().setLevel(logging.ERROR)
    elif args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    else:
        logging.getLogger().setLevel(logging.INFO)
    
    setup_colored_logging()
    
    # Show banner unless quiet
    if not args.quiet:
        print_banner()
    
    # Handle utility commands first
    if args.gui:
        try:
            from .gui import launch_gui
            launch_gui()
            return 0
        except ImportError as e:
            print_error("❌ GUI not available. Missing tkinter or other GUI dependencies.")
            print_error("   On Ubuntu/Debian, try: sudo apt-get install python3-tk")
            print_error("   On CentOS/RHEL, try: sudo yum install tkinter")
            print_error("   On macOS, tkinter should be included with Python")
            print_error(f"   Error details: {e}")
            return 1
        except Exception as e:
            print_error(f"❌ GUI failed to start: {e}")
            return 1
    
    # Initialize converter
    try:
        converter = ArticleToAudioConverter(
            output_dir=args.output_dir,
            language=args.language,
            timeout=args.timeout,
            create_subdirs=not args.no_subdirs
        )
    except Exception as e:
        print_error(f"❌ Failed to initialize converter: {e}")
        return 1
    
    # Handle utility commands
    if args.test_services:
        print_info("🔍 Testing services...")
        results = converter.test_services()
        for service, status in results.items():
            status_icon = "✅" if status else "❌"
            print_info(f"{status_icon} {service.replace('_', ' ').title()}: {'OK' if status else 'Failed'}")
        return 0 if all(results.values()) else 1
    
    if args.list_languages:
        print_info("🌐 Supported languages:")
        languages = converter.get_supported_languages()
        for code, name in sorted(languages.items()):
            print_info(f"  {code}: {name}")
        return 0
    
    if args.history is not None:
        history = converter.get_conversion_history(args.history)
        if history:
            print_info(f"📚 Last {len(history)} conversions:")
            for entry in history:
                print_info(f"  • {entry['timestamp'][:19]} - {entry['title'] or entry['url']}")
        else:
            print_info("📚 No conversion history found")
        return 0
    
    if args.storage_info:
        info = converter.get_storage_info()
        print_info("💾 Storage information:")
        print_info(f"  Files: {info['total_files']}")
        print_info(f"  Total size: {info['total_size_mb']} MB")
        print_info(f"  Directory: {info['output_directory']}")
        return 0
    
    if args.cleanup is not None:
        print_info(f"🧹 Cleaning up files older than {args.cleanup} days...")
        deleted = converter.cleanup_old_files(args.cleanup)
        print_info(f"🗑️  Deleted {deleted} files")
        return 0
    
    # Determine URL source
    url = args.url or args.url_flag
    
    if args.file:
        # Batch conversion from file
        try:
            urls = read_urls_from_file(args.file)
            success = handle_batch_conversion(converter, urls)
            return 0 if success else 1
        except (FileNotFoundError, ValueError) as e:
            print_error(f"❌ {e}")
            return 1
    
    elif url:
        # Single URL conversion
        success = handle_single_conversion(converter, url, args.output)
        return 0 if success else 1
    
    else:
        # Interactive mode
        try:
            print_info("🌐 Enter the URL of the article you want to convert:")
            url = input().strip()
            
            if not url:
                print_error("❌ No URL provided")
                return 1
            
            success = handle_single_conversion(converter, url)
            return 0 if success else 1
            
        except KeyboardInterrupt:
            print_error("\n👋 Goodbye!")
            return 0
        except EOFError:
            print_error("\n❌ No input provided")
            return 1


if __name__ == '__main__':
    sys.exit(main())
