# 🗣️ Article-to-Audio Converter

Convert any online article into a narrated MP3 audio file using Python and AI-powered text-to-speech.

---

## 📌 Purpose

This project allows users to input a URL of an article, automatically extract the main readable content using semantic HTML tags, and convert it into a spoken audio file using Google Text-to-Speech (gTTS). It's ideal for:

- Listening to articles on the go
- Accessibility use cases
- Reducing screen time
- Creating audio summaries for learning or productivity

---

## 🚀 Features

- 🌐 Accepts any public article URL
- 🧠 Extracts readable content using semantic HTML (`<article>`, `<main>`, `<p>`, etc.)
- 🎤 Converts text to speech using gTTS
- 💾 Saves the audio file with a unique name based on the URL
- 🖥️ Simple terminal-based interaction with progress messages

---

## 🧰 Requirements

- Python 3.7 or higher (tested with 3.12)
- Internet connection (for fetching articles and using gTTS)

---

## 🛠️ Setup Instructions

Follow these steps to get the project running on your machine:

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/article-to-audio.git
cd article-to-audio
```

### 2. Install Python (if not already installed)

We recommend using pyenv to manage Python versions:

```bash
pyenv install 3.12.3
pyenv virtualenv 3.12.3 article-audio-env
pyenv activate article-audio-env
```

### 3. Install Dependencies

```bash
pip install gTTS beautifulsoup4 requests
```

---

## ▶️ How to Use

1. Run the script:

```bash
python article_to_audio.py
```

2. Paste the URL of the article when prompted.

3. The script will:
   - Fetch and parse the article
   - Extract readable content
   - Convert it to speech
   - Save it as an `.mp3` file with a name based on the URL

4. You’ll see progress messages in the terminal and find the audio file in the same folder.

---

## 📁 Example

**Input URL:**

```
https://www.thoughtworks.com/insights/blog/generative-ai/five-dimensions-of-AI-adoption
```

**Output File:**

```
www_thoughtworks_com_insights_blog_generative_ai_five_dimensions_of_AI_adoption.mp3
```

---

## 🧩 Optional Enhancements

You can extend this project by:
- Adding support for multiple languages
- Saving the extracted text as a `.txt` file
- Creating a simple GUI for non-technical users
- Adding a progress bar or audio playback option

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you’d like to change.

---

## 📄 License

This project is open-source and available under the MIT License.

---

## 🙋 Need Help?

If you run into any issues, feel free to open an issue on the GitHub repository or reach out via Discussions.

```

---
