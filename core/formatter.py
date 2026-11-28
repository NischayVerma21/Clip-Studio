from pathlib import Path
import subprocess
import shutil
import re

import config


def format_video(
    input_path: str | Path,
    aspect_ratio: str,
    output_path: str | Path | None = None,
) -> Path:
    """
    Convert a video into 9:16 vertical or 16:9 landscape format.

    Supported formats:
        - 9:16
        - 16:9
    """

    input_path = Path(input_path)

    # Validate input video
    if not input_path.exists():
        raise FileNotFoundError(
            f"Input video not found: {input_path}"
        )

    # Validate aspect ratio
    supported_ratios = ["9:16", "16:9"]

    if aspect_ratio not in supported_ratios:
        raise ValueError(
            "Aspect ratio must be either '9:16' or '16:9'."
        )

    # Locate FFmpeg
    ffmpeg_path = getattr(config, "FFMPEG_PATH", None)

    if not ffmpeg_path:
        ffmpeg_path = shutil.which("ffmpeg")

    if not ffmpeg_path:
        raise RuntimeError("FFmpeg could not be found.")

    # Output dimensions and crop filter
    if aspect_ratio == "9:16":
        width = 1080
        height = 1920

    else:
        width = 1920
        height = 1080

    video_filter = (
        f"scale={width}:{height}:"
        "force_original_aspect_ratio=increase,"
        f"crop={width}:{height}"
    )

    # Create clips directory
    config.CLIPS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate output filename
    if output_path is None:
        safe_name = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            input_path.stem,
        )

        output_path = (
            config.CLIPS_DIR
            / f"{safe_name}_{aspect_ratio.replace(':', 'x')}_clean.mp4"
        )
        

    output_path = Path(output_path)

    # FFmpeg command
    command = [
        str(ffmpeg_path),
        "-y",
        "-i", str(input_path),

        # Video formatting
        "-vf", video_filter,

        # Preserve video and audio
        "-map", "0:v:0",
        "-map", "0:a?",

        # Video encoding
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",

        # Audio encoding
        "-c:a", "aac",
        "-b:a", "192k",

        # Compatibility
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
            f"Video formatting failed:\n{error.stderr}"
        ) from error

    # Verify output
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError(
            "Formatted video was not generated successfully."
        )

    return output_path


def format_video_multiple(
    input_path: str | Path,
    format_type: str,
) -> list[Path]:
    """
    Generate one or both aspect ratios.

    Supported:
        9:16
        16:9
        Both
    """

    if format_type == "Both":
        ratios = ["9:16", "16:9"]

    elif format_type in ["9:16", "16:9"]:
        ratios = [format_type]

    else:
        raise ValueError(
            "Format must be '9:16', '16:9', or 'Both'."
        )

    output_files = []

    for ratio in ratios:
        output = format_video(
            input_path=input_path,
            aspect_ratio=ratio,
        )

        output_files.append(output)

    return output_files