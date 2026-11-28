
import json
import uuid
import re
from datetime import datetime
from pathlib import Path
import shutil


# ============================================================
# STORAGE PATHS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"

LIBRARY_FILE = DATA_DIR / "clip_library.json"

COUNTER_FILE = DATA_DIR / "clip_counters.json"

CLIPS_DIR = PROJECT_DIR / "clips"


# ============================================================
# INITIALIZATION
# ============================================================

def initialize_storage():
    """Create required directories and JSON files."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)

    if not LIBRARY_FILE.exists():
        LIBRARY_FILE.write_text(
            json.dumps([], indent=4),
            encoding="utf-8",
        )

    if not COUNTER_FILE.exists():
        COUNTER_FILE.write_text(
            json.dumps({}, indent=4),
            encoding="utf-8",
        )


# ============================================================
# SAFE FILE NAMING
# ============================================================

def sanitize_filename(title):
    """Convert a title into a filesystem-safe filename."""

    title = str(title or "Untitled Video")

    # Remove filesystem-invalid characters
    title = re.sub(r'[<>:"/\\|?*]', "", title)

    # Remove control characters
    title = re.sub(r"[\x00-\x1f]", "", title)

    # Replace excessive whitespace
    title = re.sub(r"\s+", "_", title.strip())

    # Avoid excessively long filenames
    title = title[:100].strip("_")

    return title or "Untitled_Video"


# ============================================================
# CLIP COUNTER
# ============================================================

def get_next_clip_number(source_video_id):
    """
    Allocate the next clip number for a source video.

    Numbers remain persistent even if a clip is deleted.
    """

    initialize_storage()

    source_video_id = str(source_video_id or "unknown")

    try:
        with open(COUNTER_FILE, "r", encoding="utf-8") as file:
            counters = json.load(file)

    except (json.JSONDecodeError, FileNotFoundError):
        counters = {}

    next_number = counters.get(source_video_id, 0) + 1

    counters[source_video_id] = next_number

    temporary_file = COUNTER_FILE.with_suffix(".tmp")

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            counters,
            file,
            indent=4,
            ensure_ascii=False,
        )

    temporary_file.replace(COUNTER_FILE)

    return next_number


# ============================================================
# LOAD LIBRARY
# ============================================================

def load_library():
    """Load all video records from persistent storage."""

    initialize_storage()

    try:
        with open(LIBRARY_FILE, "r", encoding="utf-8") as file:
            library = json.load(file)

        return library if isinstance(library, list) else []

    except (json.JSONDecodeError, FileNotFoundError):
        return []


# ============================================================
# SAVE LIBRARY
# ============================================================

def save_library(library):
    """Save the library atomically."""

    initialize_storage()

    temporary_file = LIBRARY_FILE.with_suffix(".tmp")

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            library,
            file,
            indent=4,
            ensure_ascii=False,
        )

    temporary_file.replace(LIBRARY_FILE)


# ============================================================
# ADD VIDEO
# ============================================================

def add_video(
    video_path,
    video_url="",
    start_timestamp="",
    end_timestamp="",
    format_type="",
    subtitle_language="None",
    description="",
    hashtags="",
    source_title="",
    source_video_id="",
    clip_number=None,
):
    """Add a generated video to the persistent library."""

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(
            f"Video file not found: {video_path}"
        )

    library = load_library()

    try:
        stored_path = str(
            video_path.resolve().relative_to(
                PROJECT_DIR.resolve()
            )
        )

    except ValueError:
        stored_path = str(video_path.resolve())

    video_record = {
        "id": str(uuid.uuid4()),
        "video_path": stored_path,
        "video_url": video_url,
        "source_title": source_title,
        "source_video_id": source_video_id,
        "clip_number": clip_number,
        "start_timestamp": start_timestamp,
        "end_timestamp": end_timestamp,
        "format": format_type,
        "subtitle_language": subtitle_language,
        "description": description,
        "hashtags": hashtags,
        "created_at": datetime.now().astimezone().isoformat(),
    }

    library.insert(0, video_record)

    save_library(library)

    return video_record


# ============================================================
# UPDATE VIDEO DETAILS
# ============================================================

def update_video(
    video_id,
    description=None,
    hashtags=None,
):
    """Update a video's description and hashtags."""

    library = load_library()

    updated = False

    for video in library:
        if video.get("id") == video_id:

            if description is not None:
                video["description"] = description

            if hashtags is not None:
                video["hashtags"] = hashtags

            updated = True
            break

    if updated:
        save_library(library)

    return updated


# ============================================================
# GET VIDEO
# ============================================================

def get_video(video_id):
    """Find a video by its unique ID."""

    library = load_library()

    for video in library:
        if video.get("id") == video_id:
            return video

    return None


# ============================================================
# DELETE VIDEO
# ============================================================

def delete_video(video_id, delete_file=True):
    """
    Permanently delete a clip and all its library metadata.

    The video must be inside the clips/ directory.
    The source video's clip counter is preserved.
    """

    library = load_library()

    video_to_delete = None

    for video in library:
        if video.get("id") == video_id:
            video_to_delete = video
            break

    if video_to_delete is None:
        return False

    video_path = get_video_path(video_to_delete)

    # --------------------------------------------------------
    # SAFETY CHECK
    # --------------------------------------------------------

    if delete_file:

        clips_directory = CLIPS_DIR.resolve()

        if clips_directory not in video_path.parents:
            raise ValueError(
                "Deletion blocked: file is outside the clips directory."
            )

        if video_path.exists() and not video_path.is_file():
            raise ValueError(
                "Deletion blocked: the selected path is not a file."
            )

    # --------------------------------------------------------
    # REMOVE VIDEO FILE
    # --------------------------------------------------------

    if delete_file and video_path.is_file():

        try:
            video_path.unlink()

        except Exception as error:
            raise RuntimeError(
                f"Could not delete video file: {error}"
            )

    # --------------------------------------------------------
    # REMOVE ALL ASSOCIATED LIBRARY DATA
    # --------------------------------------------------------

    updated_library = [
        video
        for video in library
        if video.get("id") != video_id
    ]

    save_library(updated_library)

    return True
# ============================================================
# GET VIDEO FILE PATH
# ============================================================

def get_video_path(video_record):
    """Convert a stored video path into an absolute Path."""

    video_path = Path(
        video_record.get("video_path", "")
    )

    if not video_path.is_absolute():
        video_path = PROJECT_DIR / video_path

    return video_path.resolve()



def clean_temp_folder():
    """
    Delete contents of the temp folder only.
    Keep the temp folder itself.
    """

    temp_dir = PROJECT_DIR / "temp"

    temp_dir.mkdir(parents=True, exist_ok=True)

    deleted_count = 0

    for item in temp_dir.iterdir():

        try:

            if item.is_symlink() or item.is_file():
                item.unlink()

            elif item.is_dir():
                shutil.rmtree(item)

            deleted_count += 1

        except Exception as e:

            raise RuntimeError(
                f"Failed to delete '{item.name}': {e}"
            )

    return deleted_count


def clear_all_clips():
    """
    Delete everything inside the clips folder and clear the library.

    The clips folder itself is preserved.
    Clip numbering counters are preserved.
    """

    clips_dir = CLIPS_DIR

    clips_dir.mkdir(parents=True, exist_ok=True)

    deleted_count = 0

    # Delete everything inside the clips directory
    for item in clips_dir.iterdir():

        try:

            if item.is_symlink() or item.is_file():
                item.unlink()

            elif item.is_dir():
                shutil.rmtree(item)

            deleted_count += 1

        except Exception as e:

            raise RuntimeError(
                f"Failed to delete '{item.name}': {e}"
            )

    # Only clear library after the file deletion succeeds
    save_library([])

    return deleted_count
