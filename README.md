# 🗣️ Article-to-Audio Converter

A professional Python application that converts any online article into high-quality narrated MP3 audio files using AI-powered text-to-speech.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Cross-Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)]()

---

## 📌 What This Does

This application takes any article URL and automatically:
1. **Fetches** the webpage content
2. **Extracts** the main readable text using intelligent parsing
3. **Converts** the text to natural-sounding speech
4. **Saves** it as an MP3 file you can listen to anywhere

**Perfect for:**
- 🚗 Listening to articles while commuting
- 👁️ Accessibility and visual impairments
- 📚 Creating audio libraries of important content
- 🧠 Multitasking and productivity
- 🌙 Reducing screen time before bed

---

## ✨ Features

### 🎯 **For Everyone**
- 🖥️ **Easy-to-use graphical interface** - No coding required!
- 🌐 **Works with any article** - News sites, blogs, Wikipedia, etc.
- 🎤 **Natural speech** - High-quality AI voices
- 📁 **Auto-organized files** - Saves with smart naming and folders
- 🌍 **10 languages supported** - English, Spanish, French, German, and more

### 🔧 **For Technical Users**
- ⚡ **Command-line interface** - Fast batch processing
- 📦 **Pip installable** - Standard Python package
- 🔄 **Batch conversion** - Process multiple URLs at once
- 📊 **Conversion history** - Track all your conversions
- ⚙️ **Configurable** - Customize output, language, and behavior

### 🏗️ **For Developers**
- 🧩 **Modular architecture** - Easy to extend and customize
- 📝 **Comprehensive logging** - Debug and monitor conversions
- 🧪 **Error handling** - Robust against network issues and parsing failures
- 📚 **Full API** - Use as a library in your own projects

---

## 🚀 Quick Start

### 🎯 **Option 1: Easy Installation (Recommended for Everyone)**

1. **Download Python** (if you don't have it):
   - Go to [python.org](https://python.org) and download Python 3.8 or newer
   - ✅ **Windows**: Check "Add Python to PATH" during installation
   - ✅ **Mac**: Python might already be installed
   - ✅ **Linux**: Usually pre-installed

2. **Install GUI dependencies** (for graphical interface):
   - **Ubuntu/Debian**: `sudo apt-get install python3-tk`
   - **CentOS/RHEL**: `sudo yum install python3-tkinter`
   - **Arch Linux**: `sudo pacman -S tk`
   - **macOS/Windows**: Usually included with Python

3. **Download this project**:
   ```bash
   git clone https://github.com/your-username/article-to-audio.git
   cd article-to-audio
   ```

4. **Run the easy installer**:
   ```bash
   python install.py
   ```
   
5. **Start using it**:
   ```bash
   article-to-audio --gui
   ```

### 🔧 **Option 2: Manual Installation (For Technical Users)**

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install the package**:
   ```bash
   pip install -e .
   ```

3. **Start using**:
   ```bash
   article-to-audio --gui
   ```

---

## 📖 How to Use

### 🖥️ **Graphical Interface (Easiest)**

1. **Launch the GUI**:
   ```bash
   article-to-audio --gui
   ```

2. **Convert an article**:
   - Paste any article URL in the text box
   - Choose your language (English, Spanish, etc.)
   - Click "🎤 Convert to Audio"
   - Wait for the conversion to complete
   - Find your MP3 file in the `audio_files` folder!

3. **Batch convert multiple articles**:
   - Create a text file with one URL per line
   - Use "Browse" to select your file
   - Click "🎤 Convert to Audio" to process all URLs

### ⚡ **Command Line (For Power Users)**

```bash
# Convert a single article
article-to-audio https://example.com/article

# Convert with custom filename
article-to-audio -u https://example.com/article -o "my_article"

# Convert in Spanish
article-to-audio https://example.com/article --language es

# Batch convert from file
article-to-audio -f urls.txt

# Show help
article-to-audio --help
```

### 🐍 **Python API (For Developers)**

```python
from article_to_audio import ArticleToAudioConverter

# Initialize converter
converter = ArticleToAudioConverter(language='en', output_dir='my_audio')

# Convert single article
result = converter.convert_article('https://example.com/article')

if result['success']:
    print(f"Audio saved to: {result['output_file']}")
    print(f"Duration: {result['estimated_duration']:.1f} seconds")
else:
    print(f"Error: {result['error']}")
```

---

## 🌍 Supported Languages

| Code | Language | Code | Language |
|------|----------|------|----------|
| `en` | English | `pt` | Portuguese |
| `es` | Spanish | `ru` | Russian |
| `fr` | French | `ja` | Japanese |
| `de` | German | `ko` | Korean |
| `it` | Italian | `zh` | Chinese |

---

## 📁 Examples

### **Input URL:**
```
https://www.thoughtworks.com/insights/blog/generative-ai/five-dimensions-of-AI-adoption
```

### **Output:**
- **File**: `audio_files/2024-01/five_dimensions_of_AI_adoption.mp3`
- **Duration**: ~8 minutes
- **Size**: ~2.1 MB

### **Batch Processing:**
Create `urls.txt`:
```
https://example.com/article1
https://example.com/article2
https://example.com/article3
```

Run:
```bash
article-to-audio -f urls.txt --language es
```

---

## 🛠️ System Requirements

### **Minimum Requirements:**
- **Python**: 3.8 or higher
- **Internet**: Required for fetching articles and TTS
- **Storage**: 50MB + space for audio files
- **RAM**: 512MB available

### **Supported Platforms:**
- ✅ **Windows** 10/11
- ✅ **macOS** 10.14+
- ✅ **Linux** (Ubuntu, Debian, CentOS, etc.)

### **Dependencies:**
- `gTTS` - Google Text-to-Speech
- `beautifulsoup4` - HTML parsing
- `requests` - Web requests
- `lxml` - Fast XML parsing
- `colorama` - Colored terminal output
- `tqdm` - Progress bars

---

## 🔧 Configuration

The app creates a config file at `~/.article-to-audio/config.json`:

```json
{
  "language": "en",
  "output_dir": "audio_files",
  "create_subdirs": true,
  "timeout": 30,
  "slow_speech": false
}
```

Edit this file to change default settings, or use command-line options.

---

## 🚨 Troubleshooting

### **Common Issues:**

**❌ "Command not found: article-to-audio"**
- **Solution**: Restart your terminal or run `python -m article_to_audio.cli` instead

**❌ "No module named 'article_to_audio'"**
- **Solution**: Run `pip install -e .` in the project directory

**❌ "GUI not available" or tkinter errors**
- **Ubuntu/Debian**: `sudo apt-get install python3-tk`
- **CentOS/RHEL**: `sudo yum install tkinter` or `sudo dnf install python3-tkinter`
- **Arch Linux**: `sudo pacman -S tk`
- **macOS**: tkinter should be included with Python
- **Windows**: tkinter should be included with Python

**❌ "Failed to fetch article"**
- **Solution**: Check your internet connection and try a different URL
- Some sites block automated access

**❌ "gTTS service unavailable"**
- **Solution**: Check internet connection, try again later
- Google's TTS service may be temporarily down

**❌ "Permission denied" when saving files**
- **Solution**: Choose a different output directory or run with appropriate permissions

### **Getting Help:**
1. Run `article-to-audio --test-services` to check your setup
2. Check the log file in your output directory
3. Open an issue on GitHub with error details

---

## 🏗️ Advanced Usage

### **Custom Output Directory:**
```bash
article-to-audio --output-dir ~/Documents/AudioArticles https://example.com
```

### **Batch Processing with Custom Settings:**
```bash
article-to-audio -f urls.txt --language fr --output-dir french_articles --timeout 60
```

### **View Conversion History:**
```bash
article-to-audio --history 20
```

### **Clean Up Old Files:**
```bash
article-to-audio --cleanup 30  # Delete files older than 30 days
```

### **Storage Information:**
```bash
article-to-audio --storage-info
```

---

## 🧩 For Developers

### **Project Structure:**
```
article_to_audio/
├── __init__.py          # Package initialization
├── core.py              # Main orchestrator class
├── fetcher.py           # Article fetching logic
├── extractor.py         # Text extraction from HTML
├── converter.py         # Text-to-speech conversion
├── file_manager.py      # File operations and metadata
├── cli.py               # Command-line interface
├── gui.py               # Graphical user interface
├── config.py            # Configuration management
└── utils.py             # Utility functions
```

### **Extending the Application:**

```python
# Custom text processor
from article_to_audio.extractor import TextExtractor

class CustomExtractor(TextExtractor):
    def extract_text(self, html_content):
        # Your custom extraction logic
        return super().extract_text(html_content)

# Use in converter
from article_to_audio.core import ArticleToAudioConverter

converter = ArticleToAudioConverter()
converter.extractor = CustomExtractor()
```

### **Running Tests:**
```bash
python -m pytest tests/
```

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/amazing-feature`
3. **Make** your changes and add tests
4. **Test** your changes: `python -m pytest`
5. **Commit** your changes: `git commit -m 'Add amazing feature'`
6. **Push** to the branch: `git push origin feature/amazing-feature`
7. **Open** a Pull Request

### **Development Setup:**
```bash
git clone https://github.com/your-username/article-to-audio.git
cd article-to-audio
pip install -e ".[dev]"
pre-commit install
```

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

## 🙋 Support

- 📖 **Documentation**: Check this README and `--help` commands
- 🐛 **Bug Reports**: [Open an issue](https://github.com/your-username/article-to-audio/issues)
- 💡 **Feature Requests**: [Start a discussion](https://github.com/your-username/article-to-audio/discussions)
- ❓ **Questions**: Use GitHub Discussions or Stack Overflow with tag `article-to-audio`

---

## 🎉 What's Next?

After installation, try converting your first article:

1. **Find an interesting article** online
2. **Copy its URL**
3. **Run**: `article-to-audio --gui`
4. **Paste the URL** and click convert
5. **Enjoy listening!** 🎧

**Happy listening!** 🗣️✨
