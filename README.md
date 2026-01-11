# Auto‑Reddit‑TikTok 🤖📱

---

## Table of Contents

- [Description](#description)
- [Features](#features)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)
- [Contributing](#contributing)

---

## Description

**Auto‑Reddit‑TikTok** is a lightweight Python automation suite that:

1. **Scrapes** hot posts from a configurable list of subreddits.
2. **Analyzes** posts to see if they are worth posting or not using qwen2.5:4b
3. **Generates** natural‑sounding voice‑overs using a TTS engine.
4. **Combines** the audio with optional video assets to produce TikTok‑ready short videos.
5. **Uploads** the final videos to TikTok (or any other platform) via a simple uploader module.

---

## Features

| ✅  | Feature                                                                                                            |
| --- | ------------------------------------------------------------------------------------------------------------------ |
| ✅  | Asynchronous crawling of Reddit URLs with `crawl4ai`.                                                              |
| ✅  | Automatic extraction of post titles, bodies, and comments using **BeautifulSoup**.                                 |
| ✅  | Text‑to‑speech generation (male/female voice) via a custom `tts` wrapper.                                          |
| ✅  | Audio stitching & normalization with **pydub**.                                                                    |
| ✅  | Video composition (audio + optional background clips) using **moviepy** (implied by `final_clip.write_videofile`). |
| ✅  | Clean‑up utilities that purge temporary folders before each run.                                                   |
| ✅  | Simple CLI entry‑points (`main.py`, `get_posts.py`).                                                               |
| ✅  | Environment‑based configuration (`.env`).                                                                          |
| ✅  | Ready‑to‑use uploader stub for TikTok                                                                              |

---

## Installation

```bash
# 1️⃣ Clone the repository
git clone https://github.com/Bollesh/auto-reddit-tiktok.git
cd auto-reddit-tiktok

# 2️⃣ Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# 3️⃣ Install required packages
pip install -r requirements.txt
```

---

## Configuration

Create a `.env` file in the project root (the `.gitignore` already excludes it). Example:

```dotenv
# Paths
LINKS_PATH="path_to_links/links.txt"
POSTS_PATH="./posts/"
INPUT_PATH="./input/"
OUTPUT_PATH="./output/"
COOKIES_PATH="./cookies/"
```

- **`LINKS_PATH`** – Folder where links.txt is stored
- **`POSTS_PATH`** – Folder where all posts are stored
- **`INPUT_PATH`** – Folder where temporary audio clips are stored (`input/audio/`).
- **`OUTPUT_PATH`** – Folder where the final `final.wav` (and later `final.mp4`) are written.
- **`COOKIES_PATH`** – Folder where the cookies to all your accounts are stored

---

## Usage

### 1️⃣ Fetch Reddit posts

```bash
python get_posts.py
```

- The script clears `posts/` and `links/`, then crawls a hard‑coded list of subreddits (`entitledparents`, `TrueOffMyChest`, `relationship_advice`, `AmItheAsshole`, `TwoHotTakes`, `MaliciousCompliance`).
- For each subreddit it retrieves the _hot_ posts, stores the URLs, and passes them to the post generator.

### 2️⃣ Analyze posts

```bash
python analyze_posts.py
```

- The script analyzes all the posts in the posts folder, then generates a json for it with the following fields:
  - "postable": "yes/no",
    "confidence_score": 1-10,
    "gender": "male/female",
    "post": "TITLE HERE \\n\\n Full verbatim polished text...",
    "description": "Short TikTok friendly description (5-10 words)",
    "tags": ["#redditstories", "#aita", "#drama"],
    "tone": "Hopeful, Sombre, or Goofy"

### 3️⃣ Generate a TikTok video

```bash
python main.py
```

`main.py` (currently a thin wrapper) loads environment variables, imports the `generate_tiktok` function and the `upload` helper, and orchestrates the whole pipeline:

```python
import asyncio
from dotenv import load_dotenv
from uploader import upload
from tiktok_generator import generate_tiktok

load_dotenv()
# Example flow (pseudo‑code):
#   posts = load_posts()
#   for post in posts:
#       audio_len = generate_tts(post.text, gender="female")
#       video_path = generate_tiktok(audio_len, ...)
#       upload(video_path)
```

> **Tip** – Extend `main.py` to suit your workflow (e.g., filter posts, schedule uploads, add watermarks).

---

## Project Structure

```
auto-reddit-tiktok/
│
├─ .gitignore                # Ignored files & folders
├─ .env                      # Environment variables (not tracked)
├─ main.py                   # High‑level orchestration script
├─ get_posts.py              # Reddit crawling & post collection
├─ analyze_posts.py          # analyzes posts using qwen2.5:3b
├─ uploader.py               # Stub for uploading videos
├─ tiktok_generator.py       # Video composition logic (not shown)
│
├─ utils/                    # Helper utilities
│   ├─ audio.py              # TTS → audio stitching
│   ├─ post_generator.py     # Crawl4AI + BeautifulSoup parsing
|   ├─ subs.py               # generates subtitles using whisper_timestamped. Include a Roboto-Bold.ttf in the root folder for this to run
│   ├─ url_generator.py      # Build Reddit URLs per subreddit
│   ├─ utils.py              # Generic helpers (clear_folder, etc.)
|   ├─ video.py              # Generates a video by taking a clip from input/video
│   └─ tts.py                # Wrapper around the chosen TTS engine
│
├─ input/                    # Input assets (audio clips, video files)
|   ├─ music/
|   ├─ video/
│   └─ audio/
│
├─ output/                   # Final media (final.wav, final.mp4)
│
├─ cookies/                  # Cookies files of tiktok accounts in netscape format
├─ posts/                    # Raw scraped Reddit posts (JSON/HTML)
└─ links/                    # Saved URLs for debugging
```

---

## Dependencies

| Package                         | Purpose                                                |
| ------------------------------- | ------------------------------------------------------ |
| `python>=3.10`                  | Core interpreter                                       |
| `asyncio`                       | Asynchronous execution                                 |
| `python-dotenv`                 | Load `.env` variables                                  |
| `crawl4ai`                      | Headless crawling of Reddit pages                      |
| `beautifulsoup4`                | HTML parsing                                           |
| `pydub`                         | Audio concatenation & export                           |
| `moviepy` (implied)             | Video creation (`write_videofile`)                     |
| `requests` / `httpx` (optional) | HTTP calls for uploader                                |
| `tqdm` (optional)               | Progress bars                                          |
| `ffmpeg` (system binary)        | Required by `pydub`/`moviepy` for audio/video encoding |

> **System requirement** – `ffmpeg` must be installed and available in your `PATH`. On macOS: `brew install ffmpeg`; on Ubuntu: `sudo apt-get install ffmpeg`.

---

## Contributing

Contributions are welcome! Follow these steps:

1. **Fork** the repository.
2. **Create a feature branch**: `git checkout -b feature/awesome-feature`.
3. **Write tests** (if you add new functionality).
4. **Run the test suite** (if present) and ensure linting passes.
5. **Commit** with a clear message and **push** to your fork.
6. Open a **Pull Request** describing the changes.

### Coding style

- Use **PEP 8** conventions.
- Keep functions small and well‑documented.
- Add type hints where possible.

### Reporting bugs

Open an issue with a clear title, description, and steps to reproduce.

_Happy automating! 🎉_
