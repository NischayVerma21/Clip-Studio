from pathlib import Path
import subprocess
import re
import shutil

import config
from core.timestamps import timestamp_to_seconds, validate_clip_timestamps


def cut_video(
    video_path: str | Path,
    start_timestamp: str,
    end_timestamp: str,
    output_path: str | Path | None = None,
) -> Path:
    """
    Cut a video between start and end timestamps.

    Returns the path of the generated clip.
    """

    video_path = Path(video_path)

    # Validate input video
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    # Validate timestamps
    validate_clip_timestamps(start_timestamp, end_timestamp)

    start_seconds = timestamp_to_seconds(start_timestamp)
    end_seconds = timestamp_to_seconds(end_timestamp)

    duration = end_seconds - start_seconds

    # Locate FFmpeg
    ffmpeg_path = getattr(config, "FFMPEG_PATH", None)

    if not ffmpeg_path:
        ffmpeg_path = shutil.which("ffmpeg")

    if not ffmpeg_path:
        raise RuntimeError("FFmpeg could not be found.")

    # Create clips directory
    clips_dir = config.CLIPS_DIR
    clips_dir.mkdir(parents=True, exist_ok=True)

    # Generate output filename
    if output_path is None:
        safe_name = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            video_path.stem,
        )

        output_path = clips_dir / (
            f"{safe_name}_{start_seconds}_{end_seconds}.mp4"
        )

    output_path = Path(output_path)

    # FFmpeg command
    command = [
        str(ffmpeg_path),
        "-y",
        "-i", str(video_path),
        "-ss", str(start_seconds),
        "-t", str(duration),
        "-map", "0:v:0",
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(output_path),
    ]

    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )

    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"Video cutting failed:\n{error.stderr}"
        ) from error

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("Clip was not generated successfully.")

    return output_path