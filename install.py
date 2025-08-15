#!/usr/bin/env python3
"""
Easy installer script for Article-to-Audio Converter.
This script helps non-technical users install the application easily.
"""

import sys
import subprocess
import os
import platform
from pathlib import Path

def print_banner():
    """Print installation banner."""
    print("""
🗣️  Article-to-Audio Converter Installer
========================================
This installer will help you set up the Article-to-Audio Converter
on your system so you can easily convert articles to audio files.
    """)

def check_python():
    """Check if Python is installed and meets requirements."""
    print("🔍 Checking Python installation...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required.")
        print(f"   Current version: {sys.version}")
        print("\n📥 Please install Python 3.8+ from https://python.org")
        return False
    
    print(f"✅ Python {sys.version.split()[0]} found")
    return True

def check_pip():
    """Check if pip is available."""
    print("🔍 Checking pip installation...")
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', '--version'], 
                      check=True, capture_output=True)
        print("✅ pip is available")
        return True
    except subprocess.CalledProcessError:
        print("❌ pip is not available")
        print("\n📥 Please install pip: https://pip.pypa.io/en/stable/installation/")
        return False

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    
    dependencies = [
        'gTTS>=2.3.0',
        'beautifulsoup4>=4.12.0', 
        'requests>=2.31.0',
        'lxml>=4.9.0',
        'colorama>=0.4.6',
        'tqdm>=4.65.0'
    ]
    
    try:
        for dep in dependencies:
            print(f"   Installing {dep}...")
            subprocess.run([
                sys.executable, '-m', 'pip', 'install', dep
            ], check=True, capture_output=True)
        
        print("✅ All dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("\n🔧 Try running: pip install -r requirements.txt")
        return False

def install_package():
    """Install the package in development mode."""
    print("📦 Installing Article-to-Audio Converter...")
    
    try:
        # Install in editable mode
        subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-e', '.'
        ], check=True, capture_output=True)
        
        print("✅ Article-to-Audio Converter installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install package: {e}")
        return False

def test_installation():
    """Test if the installation works."""
    print("🧪 Testing installation...")
    
    try:
        # Test CLI command
        result = subprocess.run([
            'article-to-audio', '--version'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ Command-line interface is working")
            return True
        else:
            print("❌ Command-line interface test failed")
            return False
            
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ Command-line interface test failed")
        print("   You may need to restart your terminal or add Python scripts to PATH")
        return False

def create_desktop_shortcut():
    """Create desktop shortcut (Windows/Linux)."""
    system = platform.system()
    
    if system == "Windows":
        print("🖥️  Creating Windows shortcut...")
        # Windows shortcut creation would go here
        print("   Manual shortcut creation recommended on Windows")
        
    elif system == "Linux":
        print("🖥️  Creating Linux desktop entry...")
        try:
            desktop_file = Path.home() / ".local/share/applications/article-to-audio.desktop"
            desktop_file.parent.mkdir(parents=True, exist_ok=True)
            
            content = f"""[Desktop Entry]
Name=Article-to-Audio Converter
Comment=Convert articles to audio files
Exec={sys.executable} -m article_to_audio.gui
Icon=audio-x-generic
Terminal=false
Type=Application
Categories=AudioVideo;Audio;
"""
            desktop_file.write_text(content)
            print("✅ Desktop entry created")
            
        except Exception as e:
            print(f"❌ Failed to create desktop entry: {e}")
    
    else:
        print("🖥️  Desktop shortcut not supported on this platform")

def print_usage_instructions():
    """Print usage instructions."""
    print("""
🎉 Installation Complete!

HOW TO USE:

1️⃣  COMMAND LINE (for technical users):
   article-to-audio https://example.com/article
   article-to-audio --gui

2️⃣  GRAPHICAL INTERFACE (for everyone):
   Run: article-to-audio --gui
   Or search for "Article-to-Audio Converter" in your applications

3️⃣  PYTHON SCRIPT (alternative):
   python -m article_to_audio.cli https://example.com/article
   python -m article_to_audio.gui

📁 OUTPUT FILES:
   Audio files will be saved in the 'audio_files' folder
   in your current directory or home folder.

❓ NEED HELP?
   Run: article-to-audio --help
   Or: article-to-audio --gui and click the Help button

🌐 SUPPORTED LANGUAGES:
   English (en), Spanish (es), French (fr), German (de),
   Italian (it), Portuguese (pt), Russian (ru), Japanese (ja),
   Korean (ko), Chinese (zh)

Happy listening! 🎧
    """)

def main():
    """Main installer function."""
    print_banner()
    
    # Check prerequisites
    if not check_python():
        sys.exit(1)
    
    if not check_pip():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Installation failed at dependency installation step")
        sys.exit(1)
    
    # Install package
    if not install_package():
        print("\n❌ Installation failed at package installation step")
        sys.exit(1)
    
    # Test installation
    cli_works = test_installation()
    
    # Create shortcuts
    create_desktop_shortcut()
    
    # Print final instructions
    print_usage_instructions()
    
    if not cli_works:
        print("⚠️  Note: CLI commands may not work until you restart your terminal")
    
    print("✅ Installation completed successfully!")

if __name__ == '__main__':
    main()
