from pathlib import Path
import yt_dlp

import config


# ============================================================
# CLIP STUDIO - VIDEO DOWNLOADER
# ============================================================


def get_video_info(url: str) -> dict:
    """
    Extract video information without downloading the video.

    Returns:
        Dictionary containing title, duration, video ID,
        uploader, thumbnail, and webpage URL.
    """

    if not url or not url.strip():
        raise ValueError("Video URL cannot be empty.")

    url = url.strip()

    options = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "extract_flat": False,
    }

    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            info = downloader.extract_info(url, download=False)

        return {
            "id": info.get("id"),
            "title": info.get("title", "Unknown title"),
            "duration": info.get("duration"),
            "uploader": info.get("uploader", "Unknown uploader"),
            "thumbnail": info.get("thumbnail"),
            "webpage_url": info.get("webpage_url", url),
        }

    except Exception as error:
        raise RuntimeError(
            f"Unable to retrieve video information: {error}"
        ) from error


def download_video(url: str) -> Path:
    """
    Download a video to the temporary directory.

    Quality is limited to a maximum of 1080p.
    Audio and video are merged into MP4 when necessary.

    Returns:
        Path to the downloaded video file.
    """

    if not url or not url.strip():
        raise ValueError("Video URL cannot be empty.")

    url = url.strip()

    config.TEMP_DIR.mkdir(parents=True, exist_ok=True)

    output_template = str(
        config.TEMP_DIR / "%(id)s.%(ext)s"
    )

    options = {
        "format": (
            "bestvideo[height<=1080]+bestaudio/"
            "best[height<=1080]/best"
        ),
        "outtmpl": output_template,
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "retries": config.DOWNLOAD_RETRIES,
        "fragment_retries": config.DOWNLOAD_RETRIES,
        "ignoreerrors": False,
        "overwrites": True,
    }

    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            info = downloader.extract_info(url, download=True)

            if not info:
                raise RuntimeError("Download returned no video information.")

            video_id = info.get("id")

            if not video_id:
                raise RuntimeError("Unable to identify downloaded video.")

            # Locate the completed downloaded file
            possible_files = list(
                config.TEMP_DIR.glob(f"{video_id}.*")
            )

            excluded_suffixes = {
                ".part",
                ".ytdl",
                ".json",
                ".description",
                ".jpg",
                ".jpeg",
                ".png",
                ".webp",
                ".vtt",
                ".srt",
            }

            video_files = [
                file
                for file in possible_files
                if file.is_file()
                and file.suffix.lower() not in excluded_suffixes
                and file.stat().st_size > 0
            ]

            if not video_files:
                raise RuntimeError(
                    "Downloaded video file could not be located."
                )

            # Prefer MP4 if available
            mp4_files = [
                file for file in video_files
                if file.suffix.lower() == ".mp4"
            ]

            final_file = mp4_files[0] if mp4_files else video_files[0]

            return final_file

    except Exception as error:
        raise RuntimeError(
            f"Video download failed: {error}"
        ) from error
        
        
def download_video_section(
    url: str,
    start_timestamp: str,
    end_timestamp: str,
) -> Path:
    """
    Download only a selected section of a video.

    Args:
        url: Video URL.
        start_timestamp: Clip start time.
        end_timestamp: Clip end time.

    Returns:
        Path to the downloaded clip.
    """

    from core.timestamps import (
        timestamp_to_seconds,
        validate_clip_timestamps,
    )
    from yt_dlp.utils import download_range_func

    if not url or not url.strip():
        raise ValueError("Video URL cannot be empty.")

    url = url.strip()

    # Validate timestamps
    validate_clip_timestamps(
        start_timestamp,
        end_timestamp,
    )

    start_seconds = timestamp_to_seconds(start_timestamp)
    end_seconds = timestamp_to_seconds(end_timestamp)

    config.TEMP_DIR.mkdir(parents=True, exist_ok=True)

    output_template = str(
        config.TEMP_DIR / "%(id)s_selected_clip.%(ext)s"
    )

    options = {
        "format": (
            "bestvideo[height<=1080]+bestaudio/"
            "best[height<=1080]/best"
        ),
        "outtmpl": output_template,
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "retries": config.DOWNLOAD_RETRIES,
        "fragment_retries": config.DOWNLOAD_RETRIES,
        "ignoreerrors": False,
        "overwrites": True,

        # Download only the requested section
        "download_ranges": download_range_func(
            None,
            [(start_seconds, end_seconds)],
        ),

        # Ensure accurate cuts
        "force_keyframes_at_cuts": True,
    }

    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            info = downloader.extract_info(
                url,
                download=True,
            )

            if not info:
                raise RuntimeError(
                    "Section download returned no information."
                )

            video_id = info.get("id")

            if not video_id:
                raise RuntimeError(
                    "Unable to identify downloaded video."
                )

            possible_files = list(
                config.TEMP_DIR.glob(
                    f"{video_id}_selected_clip.*"
                )
            )

            excluded_suffixes = {
                ".part",
                ".ytdl",
                ".json",
                ".description",
                ".jpg",
                ".jpeg",
                ".png",
                ".webp",
                ".vtt",
                ".srt",
            }

            video_files = [
                file
                for file in possible_files
                if file.is_file()
                and file.suffix.lower() not in excluded_suffixes
                and file.stat().st_size > 0
            ]

            if not video_files:
                raise RuntimeError(
                    "Downloaded clip could not be located."
                )

            mp4_files = [
                file for file in video_files
                if file.suffix.lower() == ".mp4"
            ]

            final_file = (
                mp4_files[0]
                if mp4_files
                else video_files[0]
            )

            return final_file

    except Exception as error:
        raise RuntimeError(
            f"Selected section download failed: {error}"
        ) from error