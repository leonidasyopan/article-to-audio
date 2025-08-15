"""Graphical User Interface for the Article-to-Audio Converter."""

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    tk = None
    ttk = None
    filedialog = None
    messagebox = None
    scrolledtext = None

import threading
import queue
import webbrowser
from pathlib import Path
from typing import Optional

from .core import ArticleToAudioConverter
from .utils import format_duration, format_file_size


class ArticleToAudioGUI:
    """GUI application for Article-to-Audio Converter."""
    
    def __init__(self):
        """Initialize the GUI application."""
        self.root = tk.Tk()
        self.root.title("Article-to-Audio Converter v1.0.0")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Initialize converter
        self.converter = None
        self.conversion_thread = None
        self.progress_queue = queue.Queue()
        
        # Setup GUI
        self.setup_styles()
        self.create_widgets()
        self.setup_layout()
        
        # Start progress checker
        self.check_progress()
    
    def setup_styles(self):
        """Setup custom styles for the GUI."""
        style = ttk.Style()
        
        # Configure styles
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        style.configure('Heading.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Success.TLabel', foreground='green')
        style.configure('Error.TLabel', foreground='red')
    
    def create_widgets(self):
        """Create all GUI widgets."""
        # Main frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        
        # Title
        self.title_label = ttk.Label(
            self.main_frame,
            text="🗣️ Article-to-Audio Converter",
            style='Title.TLabel'
        )
        
        # URL input section
        self.url_frame = ttk.LabelFrame(self.main_frame, text="Article URL", padding="10")
        
        self.url_label = ttk.Label(self.url_frame, text="Enter the URL of the article:")
        self.url_entry = ttk.Entry(self.url_frame, width=60)
        self.url_entry.bind('<Return>', lambda e: self.start_conversion())
        
        # File input section
        self.file_frame = ttk.LabelFrame(self.main_frame, text="Batch Conversion", padding="10")
        
        self.file_label = ttk.Label(self.file_frame, text="Or select a file with URLs:")
        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(self.file_frame, textvariable=self.file_path_var, width=50)
        self.browse_button = ttk.Button(self.file_frame, text="Browse", command=self.browse_file)
        
        # Options section
        self.options_frame = ttk.LabelFrame(self.main_frame, text="Options", padding="10")
        
        # Language selection
        self.lang_label = ttk.Label(self.options_frame, text="Language:")
        self.lang_var = tk.StringVar(value="en")
        self.lang_combo = ttk.Combobox(
            self.options_frame,
            textvariable=self.lang_var,
            values=["en", "es", "fr", "de", "it", "pt", "ru", "ja", "ko", "zh"],
            state="readonly",
            width=10
        )
        
        # Output directory
        self.output_label = ttk.Label(self.options_frame, text="Output Directory:")
        self.output_var = tk.StringVar(value="audio_files")
        self.output_entry = ttk.Entry(self.options_frame, textvariable=self.output_var, width=30)
        self.output_browse_button = ttk.Button(
            self.options_frame,
            text="Browse",
            command=self.browse_output_dir
        )
        
        # Custom filename
        self.filename_label = ttk.Label(self.options_frame, text="Custom Filename (optional):")
        self.filename_var = tk.StringVar()
        self.filename_entry = ttk.Entry(self.options_frame, textvariable=self.filename_var, width=30)
        
        # Control buttons
        self.button_frame = ttk.Frame(self.main_frame)
        
        self.convert_button = ttk.Button(
            self.button_frame,
            text="🎤 Convert to Audio",
            command=self.start_conversion,
            style='Accent.TButton'
        )
        
        self.test_button = ttk.Button(
            self.button_frame,
            text="🔍 Test Services",
            command=self.test_services
        )
        
        self.history_button = ttk.Button(
            self.button_frame,
            text="📚 View History",
            command=self.show_history
        )
        
        self.help_button = ttk.Button(
            self.button_frame,
            text="❓ Help",
            command=self.show_help
        )
        
        # Progress section
        self.progress_frame = ttk.LabelFrame(self.main_frame, text="Progress", padding="10")
        
        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            mode='indeterminate'
        )
        
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = ttk.Label(self.progress_frame, textvariable=self.status_var)
        
        # Results section
        self.results_frame = ttk.LabelFrame(self.main_frame, text="Results", padding="10")
        
        self.results_text = scrolledtext.ScrolledText(
            self.results_frame,
            height=8,
            width=70,
            wrap=tk.WORD
        )
        
        # Bottom buttons
        self.bottom_frame = ttk.Frame(self.main_frame)
        
        self.open_folder_button = ttk.Button(
            self.bottom_frame,
            text="📁 Open Output Folder",
            command=self.open_output_folder,
            state='disabled'
        )
        
        self.clear_button = ttk.Button(
            self.bottom_frame,
            text="🗑️ Clear Results",
            command=self.clear_results
        )
    
    def setup_layout(self):
        """Setup the layout of all widgets."""
        # Main frame
        self.main_frame.grid(row=0, column=0, sticky='nsew')
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Configure main frame grid
        self.main_frame.columnconfigure(0, weight=1)
        
        # Title
        self.title_label.grid(row=0, column=0, pady=(0, 20))
        
        # URL input
        self.url_frame.grid(row=1, column=0, sticky='ew', pady=(0, 10))
        self.url_frame.columnconfigure(0, weight=1)
        
        self.url_label.grid(row=0, column=0, sticky='w', pady=(0, 5))
        self.url_entry.grid(row=1, column=0, sticky='ew')
        
        # File input
        self.file_frame.grid(row=2, column=0, sticky='ew', pady=(0, 10))
        self.file_frame.columnconfigure(1, weight=1)
        
        self.file_label.grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 5))
        self.file_entry.grid(row=1, column=0, sticky='ew', padx=(0, 5))
        self.browse_button.grid(row=1, column=1, sticky='w')
        
        # Options
        self.options_frame.grid(row=3, column=0, sticky='ew', pady=(0, 10))
        self.options_frame.columnconfigure(1, weight=1)
        self.options_frame.columnconfigure(3, weight=1)
        
        self.lang_label.grid(row=0, column=0, sticky='w', padx=(0, 5))
        self.lang_combo.grid(row=0, column=1, sticky='w', padx=(0, 20))
        
        self.output_label.grid(row=0, column=2, sticky='w', padx=(0, 5))
        self.output_entry.grid(row=0, column=3, sticky='ew', padx=(0, 5))
        self.output_browse_button.grid(row=0, column=4, sticky='w')
        
        self.filename_label.grid(row=1, column=0, columnspan=2, sticky='w', pady=(10, 5))
        self.filename_entry.grid(row=2, column=0, columnspan=5, sticky='ew')
        
        # Control buttons
        self.button_frame.grid(row=4, column=0, pady=(0, 10))
        
        self.convert_button.grid(row=0, column=0, padx=(0, 10))
        self.test_button.grid(row=0, column=1, padx=(0, 10))
        self.history_button.grid(row=0, column=2, padx=(0, 10))
        self.help_button.grid(row=0, column=3)
        
        # Progress
        self.progress_frame.grid(row=5, column=0, sticky='ew', pady=(0, 10))
        self.progress_frame.columnconfigure(0, weight=1)
        
        self.progress_bar.grid(row=0, column=0, sticky='ew', pady=(0, 5))
        self.status_label.grid(row=1, column=0, sticky='w')
        
        # Results
        self.results_frame.grid(row=6, column=0, sticky='nsew', pady=(0, 10))
        self.results_frame.columnconfigure(0, weight=1)
        self.results_frame.rowconfigure(0, weight=1)
        self.main_frame.rowconfigure(6, weight=1)
        
        self.results_text.grid(row=0, column=0, sticky='nsew')
        
        # Bottom buttons
        self.bottom_frame.grid(row=7, column=0)
        
        self.open_folder_button.grid(row=0, column=0, padx=(0, 10))
        self.clear_button.grid(row=0, column=1)
    
    def browse_file(self):
        """Browse for a file containing URLs."""
        filename = filedialog.askopenfilename(
            title="Select file with URLs",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.file_path_var.set(filename)
    
    def browse_output_dir(self):
        """Browse for output directory."""
        directory = filedialog.askdirectory(
            title="Select output directory"
        )
        if directory:
            self.output_var.set(directory)
    
    def initialize_converter(self):
        """Initialize the converter with current settings."""
        try:
            self.converter = ArticleToAudioConverter(
                output_dir=self.output_var.get() or "audio_files",
                language=self.lang_var.get(),
                create_subdirs=True
            )
            return True
        except Exception as e:
            self.log_result(f"❌ Failed to initialize converter: {e}", "error")
            return False
    
    def start_conversion(self):
        """Start the conversion process in a separate thread."""
        if self.conversion_thread and self.conversion_thread.is_alive():
            messagebox.showwarning("Warning", "Conversion already in progress!")
            return
        
        # Get input
        url = self.url_entry.get().strip()
        file_path = self.file_path_var.get().strip()
        
        if not url and not file_path:
            messagebox.showerror("Error", "Please enter a URL or select a file with URLs")
            return
        
        # Initialize converter
        if not self.initialize_converter():
            return
        
        # Start conversion thread
        self.conversion_thread = threading.Thread(
            target=self._conversion_worker,
            args=(url, file_path),
            daemon=True
        )
        self.conversion_thread.start()
        
        # Update UI
        self.convert_button.config(state='disabled')
        self.progress_bar.start()
        self.status_var.set("Starting conversion...")
    
    def _conversion_worker(self, url: str, file_path: str):
        """Worker thread for conversion process."""
        try:
            if file_path:
                # Batch conversion
                self.progress_queue.put(("status", "Reading URLs from file..."))
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                
                if not urls:
                    self.progress_queue.put(("error", "No URLs found in file"))
                    return
                
                self.progress_queue.put(("status", f"Converting {len(urls)} articles..."))
                results = self.converter.convert_multiple(urls)
                
                # Process results
                successful = sum(1 for r in results if r['success'])
                self.progress_queue.put(("batch_result", results, successful, len(urls)))
                
            else:
                # Single conversion
                custom_filename = self.filename_var.get().strip() or None
                self.progress_queue.put(("status", "Converting article..."))
                
                result = self.converter.convert_article(url, custom_filename)
                self.progress_queue.put(("single_result", result))
                
        except Exception as e:
            self.progress_queue.put(("error", str(e)))
    
    def check_progress(self):
        """Check for progress updates from the conversion thread."""
        try:
            while True:
                item = self.progress_queue.get_nowait()
                
                if item[0] == "status":
                    self.status_var.set(item[1])
                
                elif item[0] == "error":
                    self.log_result(f"❌ Error: {item[1]}", "error")
                    self._conversion_finished()
                
                elif item[0] == "single_result":
                    result = item[1]
                    if result['success']:
                        self.log_result("✅ Conversion completed successfully!", "success")
                        self.log_result(f"📁 Output file: {result['output_file']}")
                        self.log_result(f"📖 Title: {result['title']}")
                        if result['author']:
                            self.log_result(f"✍️  Author: {result['author']}")
                        self.log_result(f"📊 Words: {result['word_count']}, Duration: ~{format_duration(result['estimated_duration'])}")
                        self.log_result(f"💾 File size: {format_file_size(result['file_size_bytes'])}")
                        self.open_folder_button.config(state='normal')
                    else:
                        self.log_result(f"❌ Conversion failed: {result['error']}", "error")
                    self._conversion_finished()
                
                elif item[0] == "batch_result":
                    results, successful, total = item[1], item[2], item[3]
                    self.log_result(f"📊 Batch conversion completed: {successful}/{total} successful", 
                                  "success" if successful == total else "warning")
                    
                    for result in results:
                        if result['success']:
                            self.log_result(f"✅ {result['title']}: {result['output_file']}")
                        else:
                            self.log_result(f"❌ {result['url']}: {result['error']}", "error")
                    
                    if successful > 0:
                        self.open_folder_button.config(state='normal')
                    self._conversion_finished()
                
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.check_progress)
    
    def _conversion_finished(self):
        """Handle conversion completion."""
        self.progress_bar.stop()
        self.convert_button.config(state='normal')
        self.status_var.set("Ready")
    
    def test_services(self):
        """Test if required services are accessible."""
        if not self.initialize_converter():
            return
        
        self.log_result("🔍 Testing services...")
        
        def test_worker():
            try:
                results = self.converter.test_services()
                self.progress_queue.put(("service_test", results))
            except Exception as e:
                self.progress_queue.put(("error", f"Service test failed: {e}"))
        
        # Add service test handling to progress checker
        def check_service_test():
            try:
                item = self.progress_queue.get_nowait()
                if item[0] == "service_test":
                    results = item[1]
                    for service, status in results.items():
                        status_icon = "✅" if status else "❌"
                        service_name = service.replace('_', ' ').title()
                        self.log_result(f"{status_icon} {service_name}: {'OK' if status else 'Failed'}")
                return
            except queue.Empty:
                self.root.after(100, check_service_test)
        
        threading.Thread(target=test_worker, daemon=True).start()
        check_service_test()
    
    def show_history(self):
        """Show conversion history."""
        if not self.initialize_converter():
            return
        
        history = self.converter.get_conversion_history(20)
        
        if not history:
            self.log_result("📚 No conversion history found")
            return
        
        self.log_result(f"📚 Last {len(history)} conversions:")
        for entry in history:
            timestamp = entry['timestamp'][:19].replace('T', ' ')
            title = entry['title'] or "Untitled"
            self.log_result(f"  • {timestamp} - {title}")
    
    def show_help(self):
        """Show help information."""
        help_text = """
🗣️ Article-to-Audio Converter Help

BASIC USAGE:
1. Enter an article URL in the URL field
2. Optionally customize the language and output settings
3. Click "Convert to Audio" to start the conversion

BATCH CONVERSION:
1. Create a text file with one URL per line
2. Use the "Browse" button to select the file
3. Click "Convert to Audio" to process all URLs

SUPPORTED LANGUAGES:
en=English, es=Spanish, fr=French, de=German, it=Italian,
pt=Portuguese, ru=Russian, ja=Japanese, ko=Korean, zh=Chinese

FEATURES:
• Automatic content extraction from articles
• Multiple language support
• Batch processing
• Conversion history
• File organization by date

For more information, visit the project repository.
        """
        
        # Create help window
        help_window = tk.Toplevel(self.root)
        help_window.title("Help - Article-to-Audio Converter")
        help_window.geometry("600x500")
        
        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, help_text)
        text_widget.config(state=tk.DISABLED)
        
        # Close button
        close_button = ttk.Button(help_window, text="Close", command=help_window.destroy)
        close_button.pack(pady=10)
    
    def open_output_folder(self):
        """Open the output folder in file manager."""
        output_dir = Path(self.output_var.get() or "audio_files")
        
        if output_dir.exists():
            import subprocess
            import platform
            
            system = platform.system()
            try:
                if system == "Windows":
                    subprocess.run(["explorer", str(output_dir)])
                elif system == "Darwin":  # macOS
                    subprocess.run(["open", str(output_dir)])
                else:  # Linux
                    subprocess.run(["xdg-open", str(output_dir)])
            except Exception as e:
                messagebox.showerror("Error", f"Could not open folder: {e}")
        else:
            messagebox.showwarning("Warning", "Output folder does not exist yet")
    
    def clear_results(self):
        """Clear the results text area."""
        self.results_text.delete(1.0, tk.END)
    
    def log_result(self, message: str, level: str = "info"):
        """Log a result message to the results text area."""
        self.results_text.insert(tk.END, message + "\n")
        self.results_text.see(tk.END)
        
        # Color coding based on level
        if level == "error":
            # Add red color tag (simplified)
            pass
        elif level == "success":
            # Add green color tag (simplified)
            pass
    
    def run(self):
        """Run the GUI application."""
        self.root.mainloop()


def launch_gui():
    """Launch the GUI application."""
    if not TKINTER_AVAILABLE:
        raise ImportError("tkinter is not available. On Ubuntu/Debian, install with: sudo apt-get install python3-tk")
    
    app = ArticleToAudioGUI()
    app.run()
