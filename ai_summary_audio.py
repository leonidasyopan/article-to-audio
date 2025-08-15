import requests
from bs4 import BeautifulSoup
from gtts import gTTS
import time
import re
from urllib.parse import urlparse

# Step 1: Prompt user for URL
url = input("🌐 Enter the URL of the article you want to convert to audio:\n")

print("🔄 Fetching the webpage...")
response = requests.get(url)

# Step 2: Parse HTML content
print("🧠 Parsing the content...")
soup = BeautifulSoup(response.text, 'html.parser')

# Step 3: Extract readable text using semantic tags
print("🔍 Extracting readable text...")
text_elements = []

for tag in soup.find_all(['article', 'main', 'section', 'p', 'h1', 'h2', 'h3']):
    if tag.string:
        text_elements.append(tag.string.strip())
    else:
        text_elements.append(tag.get_text(strip=True))

full_text = '\n'.join(text_elements)

# Step 4: Convert text to speech
print("🎤 Converting text to speech...")
tts = gTTS(text=full_text, lang='en')

# Step 5: Generate a unique and safe filename based on the URL
parsed_url = urlparse(url)
domain = parsed_url.netloc.replace('.', '_')
path = re.sub(r'[^a-zA-Z0-9]', '_', parsed_url.path)
filename_base = f"{domain}{path}".strip('_')
output_filename = f"{filename_base}.mp3"

# Step 6: Save audio file
print(f"💾 Saving audio file as '{output_filename}'...")
tts.save(output_filename)

print("✅ Done! Your audio file is ready.")
