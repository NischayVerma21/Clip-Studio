# 🎬 Clip Studio

**A local video clipping workspace built with Streamlit.**

Clip Studio helps turn long videos into short, shareable clips. Download
videos, select specific timestamps, format clips for different
platforms, generate subtitles, and manage your clips---all from a simple
local interface.

## ✨ Features

### 🎥 Video Clipping

-   Download videos using a video URL.
-   Select custom start and end timestamps.
-   Extract specific sections from longer videos.

### 📱 Video Formatting

-   **9:16 Vertical** format for Shorts, Reels, and TikTok.
-   **16:9 Horizontal** format for standard video content.
-   Automatic video formatting using FFmpeg.

### 📝 Subtitles

-   Local speech transcription using Faster-Whisper.
-   Supports Hindi and English transcription.
-   Subtitle generation and optional subtitle burning.

### 📚 Clip Library

-   Save generated clips locally.
-   Browse clips using a carousel-style interface.
-   Preview videos in the application.
-   Edit descriptions and hashtags.
-   Copy metadata to clipboard.
-   Download clips.
-   Delete individual clips with confirmation.

### 🗂️ Storage Management

-   Clean temporary processing files.
-   Clear all saved clips.
-   Confirmation safeguards for destructive actions.
-   Persistent clip numbering.

### 🔒 Local Processing

Clip Studio is designed to run locally on your computer. Video
processing, formatting, and transcription are handled locally using
installed tools and models.

## 🛠️ Tech Stack

  Technology       Purpose
  ---------------- --------------------------------------------------
  Python           Core application logic
  Streamlit        User interface
  FFmpeg           Video cutting, formatting and subtitle rendering
  yt-dlp           Video downloading
  Faster-Whisper   Speech transcription
  PyAV             Media processing support
  pysubs2          Subtitle handling

## 📸 Workflow

1.  Paste a video URL.
2.  Select the timestamps for the desired clip.
3.  Choose the output aspect ratio.
4.  Enable subtitles if required.
5.  Generate the final clip.
6.  Preview the video.
7.  Edit the description and hashtags.
8.  Copy metadata or download the clip.

## 📂 Project Structure

``` text
clip_studio/
├── app.py
├── config.py
├── core/
│   ├── timestamps.py
│   ├── downloader.py
│   ├── cutter.py
│   ├── formatter.py
│   ├── transcribe.py
│   ├── subtitles.py
│   ├── storage.py
│   └── utils.py
├── ui/
│   ├── input_panel.py
│   ├── clip_queue.py
│   ├── library.py
│   └── ...
├── fonts/
│   ├── NotoSans.ttf
│   └── NotoSansDevanagari.ttf
├── clips/
├── temp/
├── data/
├── tests/
├── requirements.txt
└── README.md
```

## ⚙️ Requirements

-   Python 3
-   FFmpeg
-   Git

FFmpeg is required for video cutting, formatting, and subtitle
rendering. Download it from [ffmpeg.org](https://ffmpeg.org/).

## 🚀 Installation

### 1. Clone the repository

``` bash
git clone https://github.com/YOUR_USERNAME/clip-studio.git
cd clip-studio
```

### 2. Create a virtual environment

``` bash
python3 -m venv .venv
```

### 3. Activate it (macOS/Linux)

``` bash
source .venv/bin/activate
```

### 4. Install dependencies

``` bash
pip install -r requirements.txt
```

### 5. Run the application

``` bash
streamlit run app.py
```

The application usually opens at `http://localhost:8501`.

## 💻 Running Clip Studio

``` bash
cd clip-studio
source .venv/bin/activate
streamlit run app.py
```

Stop the application with `Ctrl + C`. Deactivate the virtual environment
with:

``` bash
deactivate
```

## 📁 Local Storage

  Folder     Purpose
  ---------- ------------------------------------------------
  `clips/`   Final generated video clips
  `temp/`    Temporary processing files
  `data/`    Local application data and library information

The application includes tools to clean temporary files and remove saved
clips.

## ⚠️ Notes

-   Clip Studio is currently designed as a local application.
-   Video processing requires sufficient local storage and computing
    resources.
-   Transcription time depends on video length and hardware.
-   FFmpeg must be properly installed and configured.
-   Download videos only when you have permission and comply with
    applicable platform terms and copyright laws.

## 🔮 Future Improvements

-   Improved processing progress indicators.
-   More subtitle customization.
-   Clip search and filtering.
-   Persistent application settings.
-   Improved error handling.
-   Packaging as a standalone macOS application.

## 👨‍💻 Author

Developed as a personal project to simplify video clipping, formatting,
transcription, and clip management through a local interface.

## 📄 License

Add a license if you intend to make the project publicly available. If
the repository is for personal use, it can remain private without a
license.
