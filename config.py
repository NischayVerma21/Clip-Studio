from pathlib import Path
import shutil

# ============================================================
# CLIP STUDIO - CENTRAL CONFIGURATION
# ============================================================

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

# The folder where this config.py file is located
BASE_DIR = Path(__file__).resolve().parent

CORE_DIR = BASE_DIR / "core"
UI_DIR = BASE_DIR / "ui"
TESTS_DIR = BASE_DIR / "tests"

CLIPS_DIR = BASE_DIR / "clips"
TEMP_DIR = BASE_DIR / "temp"
FONTS_DIR = BASE_DIR / "fonts"

# Font paths
LATIN_FONT = FONTS_DIR / "NotoSans.ttf"
DEVANAGARI_FONT = FONTS_DIR / "NotoSansDevanagari.ttf"


# ------------------------------------------------------------
# 2. EXTERNAL TOOLS
# ------------------------------------------------------------

# Homebrew ffmpeg-full installation
FFMPEG_DIR = Path("/opt/homebrew/opt/ffmpeg-full/bin")

FFMPEG_PATH = FFMPEG_DIR / "ffmpeg"
FFPROBE_PATH = FFMPEG_DIR / "ffprobe"

# Fallback to system PATH if the above paths don't exist
if not FFMPEG_PATH.exists():
    FFMPEG_PATH = Path(shutil.which("ffmpeg") or "ffmpeg")

if not FFPROBE_PATH.exists():
    FFPROBE_PATH = Path(shutil.which("ffprobe") or "ffprobe")


# ------------------------------------------------------------
# 3. VIDEO OUTPUT SETTINGS
# ------------------------------------------------------------

# Supported output formats
OUTPUT_FORMATS = ["9:16", "16:9", "Both"]

# Vertical video dimensions
VERTICAL_WIDTH = 1080
VERTICAL_HEIGHT = 1920

# Horizontal video dimensions
HORIZONTAL_WIDTH = 1920
HORIZONTAL_HEIGHT = 1080

# Video encoding
VIDEO_CODEC = "libx264"
AUDIO_CODEC = "aac"
PIXEL_FORMAT = "yuv420p"

# MP4 optimization
FASTSTART = True


# ------------------------------------------------------------
# 4. CROPPING SETTINGS
# ------------------------------------------------------------

# Available crop modes for vertical videos
CROP_MODES = ["center", "blur", "manual"]

# Default crop mode
DEFAULT_CROP_MODE = "center"

# Manual crop offset
# 0.0 = left, 0.5 = center, 1.0 = right
DEFAULT_CROP_OFFSET = 0.5


# ------------------------------------------------------------
# 5. CLIP LENGTH WARNINGS
# ------------------------------------------------------------

# Warning threshold for vertical videos (seconds)
VERTICAL_CLIP_WARNING_SECONDS = 60

# Warning threshold for horizontal videos (seconds)
HORIZONTAL_CLIP_WARNING_SECONDS = 180

# These are warnings, not hard restrictions.
# Users will still be allowed to generate longer clips.


# ------------------------------------------------------------
# 6. DOWNLOAD SETTINGS
# ------------------------------------------------------------

# Small buffer around requested timestamps when downloading
DOWNLOAD_BUFFER_SECONDS = 5

# Maximum video resolution to download
MAX_DOWNLOAD_HEIGHT = 1080

# Download retries
DOWNLOAD_RETRIES = 3


# ------------------------------------------------------------
# 7. SUBTITLE SETTINGS
# ------------------------------------------------------------

# Subtitles are disabled by default
DEFAULT_SUBTITLES_ENABLED = False

# Available subtitle modes
SUBTITLE_MODES = ["Hindi", "English", "Both"]

# Default subtitle mode
DEFAULT_SUBTITLE_MODE = "Hindi"

# Font sizes
VERTICAL_SUBTITLE_FONT_SIZE = 30
HORIZONTAL_SUBTITLE_FONT_SIZE = 42

# Subtitle styling
SUBTITLE_FONT_COLOR = "white"
SUBTITLE_OUTLINE_COLOR = "black"
SUBTITLE_OUTLINE_WIDTH = 3

# Subtitle positioning
VERTICAL_SUBTITLE_MARGIN = 22
HORIZONTAL_SUBTITLE_MARGIN = 60


# ------------------------------------------------------------
# 8. WHISPER TRANSCRIPTION SETTINGS
# ------------------------------------------------------------

# Whisper model
WHISPER_MODEL = "small"

# CPU processing
WHISPER_DEVICE = "cpu"

# Lower memory usage for your Mac's 8GB RAM
WHISPER_COMPUTE_TYPE = "int8"

# Audio extraction settings
AUDIO_SAMPLE_RATE = 16000
AUDIO_CHANNELS = 1


# ------------------------------------------------------------
# 9. CLIP NAMING
# ------------------------------------------------------------

# Video filename format
# Example:
# projectname_01_0123-0158_9x16_clean.mp4

VIDEO_FILENAME_SUFFIX_CLEAN = "_clean"
VIDEO_FILENAME_SUFFIX_SUBTITLE = "_sub"

# Clip numbering starts from 1
STARTING_CLIP_NUMBER = 1


# ------------------------------------------------------------
# 10. STORAGE SETTINGS
# ------------------------------------------------------------

# Each clip will have a JSON metadata file
CLIP_METADATA_EXTENSION = ".json"

# Transcript format
TRANSCRIPT_EXTENSION = ".json"

# Subtitle formats
SUBTITLE_EXTENSION = ".srt"

# Automatically clean temporary files
AUTO_CLEAN_TEMP = True


# ------------------------------------------------------------
# 11. UI SETTINGS
# ------------------------------------------------------------

APP_TITLE = "Clip Studio"
APP_ICON = "🎬"

PAGE_LAYOUT = "wide"

# Instagram caption character limit
POST_CAPTION_MAX_LENGTH = 2200


# ------------------------------------------------------------
# 12. CREATE REQUIRED DIRECTORIES
# ------------------------------------------------------------

# Ensure required folders exist when the application starts
for directory in [
    CLIPS_DIR,
    TEMP_DIR,
    FONTS_DIR,
    CORE_DIR,
    UI_DIR,
    TESTS_DIR,
]:
    directory.mkdir(parents=True, exist_ok=True)