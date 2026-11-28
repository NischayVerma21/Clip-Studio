from pathlib import Path
import json

import config


# ============================================================
# CLIP STUDIO - SUBTITLE GENERATION
# ============================================================


# ------------------------------------------------------------
# 1. CONVERT SECONDS TO SRT TIMESTAMP
# ------------------------------------------------------------

def seconds_to_srt_timestamp(seconds):
    """
    Convert seconds into SRT timestamp format.

    Example:
        65.5 -> 00:01:05,500
    """

    if seconds < 0:
        seconds = 0

    total_milliseconds = round(seconds * 1000)

    hours = total_milliseconds // 3_600_000

    minutes = (
        total_milliseconds % 3_600_000
    ) // 60_000

    remaining_milliseconds = (
        total_milliseconds % 60_000
    )

    seconds_part = remaining_milliseconds // 1000

    milliseconds = remaining_milliseconds % 1000

    return (
        f"{hours:02}:{minutes:02}:{seconds_part:02},"
        f"{milliseconds:03}"
    )


# ------------------------------------------------------------
# 2. CONVERT TRANSCRIPT TO SRT
# ------------------------------------------------------------

def transcript_to_srt(transcript):
    """
    Convert transcript dictionary into SRT subtitle text.

    Expected transcript structure:

    {
        "language": "en",
        "language_probability": 0.96,
        "segments": [
            {
                "start": 0.0,
                "end": 2.0,
                "text": "Hello everyone"
            }
        ]
    }
    """

    if not isinstance(transcript, dict):
        raise ValueError(
            "Transcript must be a dictionary."
        )

    segments = transcript.get("segments")

    if not isinstance(segments, list):
        raise ValueError(
            "Transcript does not contain valid segments."
        )

    subtitle_entries = []

    subtitle_number = 1

    for segment in segments:

        start = segment.get("start")
        end = segment.get("end")
        text = segment.get("text", "").strip()

        # Skip empty subtitles
        if not text:
            continue

        # Validate timestamps
        if start is None or end is None:
            continue

        if end <= start:
            continue

        start_timestamp = seconds_to_srt_timestamp(start)

        end_timestamp = seconds_to_srt_timestamp(end)

        subtitle_entry = (
            f"{subtitle_number}\n"
            f"{start_timestamp} --> {end_timestamp}\n"
            f"{text}\n"
        )

        subtitle_entries.append(subtitle_entry)

        subtitle_number += 1

    return "\n".join(subtitle_entries)


# ------------------------------------------------------------
# 3. SAVE SRT FILE
# ------------------------------------------------------------

def save_srt(
    transcript,
    output_path=None,
    video_path=None,
):
    """
    Convert transcript to SRT and save it.

    Returns the saved SRT file path.
    """

    # Determine output location
    if output_path is None:

        if video_path is not None:

            video_path = Path(video_path)

            output_path = (
                config.CLIPS_DIR
                / f"{video_path.stem}.srt"
            )

        else:

            output_path = (
                config.TEMP_DIR
                / "subtitles.srt"
            )

    output_path = Path(output_path)

    # Ensure destination directory exists
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Generate subtitle text
    srt_content = transcript_to_srt(transcript)

    # Save using UTF-8 encoding
    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as file:

        file.write(srt_content)

    return output_path


# ------------------------------------------------------------
# 4. LOAD TRANSCRIPT JSON
# ------------------------------------------------------------

def load_transcript(transcript_path):
    """
    Load transcript JSON file.
    """

    transcript_path = Path(transcript_path)

    if not transcript_path.exists():
        raise FileNotFoundError(
            f"Transcript not found: {transcript_path}"
        )

    with open(
        transcript_path,
        "r",
        encoding="utf-8",
    ) as file:

        transcript = json.load(file)

    return transcript


# ------------------------------------------------------------
# 5. CONVERT JSON TRANSCRIPT TO SRT
# ------------------------------------------------------------

def convert_transcript_to_srt(
    transcript_path,
    output_path=None,
):
    """
    Load a saved transcript JSON file,
    convert it to SRT, and save it.

    Returns the output SRT path.
    """

    transcript_path = Path(transcript_path)

    transcript = load_transcript(transcript_path)

    if output_path is None:

        output_path = (
            transcript_path.parent
            / f"{transcript_path.stem.replace('_transcript', '')}.srt"
        )

    return save_srt(
        transcript=transcript,
        output_path=output_path,
    )
    
    
    
    
def burn_subtitles(
    video_path,
    subtitle_path,
    aspect_ratio="9:16",
    output_path=None
):
    """
    Burn subtitles permanently into a video using FFmpeg/libass.
    """

    import subprocess
    import shutil
    from pathlib import Path
    import config

    video_path = Path(video_path)
    subtitle_path = Path(subtitle_path)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    if not subtitle_path.exists():
        raise FileNotFoundError(f"Subtitle file not found: {subtitle_path}")

    if aspect_ratio not in ("9:16", "16:9"):
        raise ValueError("Aspect ratio must be '9:16' or '16:9'")

    # Select subtitle settings based on video orientation
    if aspect_ratio == "9:16":
        font_size = config.VERTICAL_SUBTITLE_FONT_SIZE
        margin_vertical = config.VERTICAL_SUBTITLE_MARGIN
    else:
        font_size = config.HORIZONTAL_SUBTITLE_FONT_SIZE
        margin_vertical = config.HORIZONTAL_SUBTITLE_MARGIN

    # Default output filename
    if output_path is None:
        output_path = config.CLIPS_DIR / f"{video_path.stem}_subtitled.mp4"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    ffmpeg_path = config.FFMPEG_PATH

    # Escape paths for FFmpeg subtitle filter
    def escape_filter_path(path):
        path = str(path.resolve())
        path = path.replace("\\", "\\\\")
        path = path.replace(":", "\\:")
        path = path.replace("'", "\\'")
        path = path.replace(",", "\\,")
        return path

    escaped_subtitle = escape_filter_path(subtitle_path)
    escaped_fonts = escape_filter_path(config.FONTS_DIR)

    # Subtitle styling
    force_style = (
        f"FontName=Noto Sans,"
        f"FontSize={font_size},"
        f"PrimaryColour=&HFFFFFF&,"
        f"OutlineColour=&H000000&,"
        f"BorderStyle=1,"
        f"Outline={config.SUBTITLE_OUTLINE_WIDTH},"
        f"Shadow=0,"
        f"Alignment=2,"
        f"MarginV={margin_vertical}"
    )

    subtitle_filter = (
        f"subtitles='{escaped_subtitle}'"
        f":fontsdir='{escaped_fonts}'"
        f":force_style='{force_style}'"
    )

    command = [
        str(ffmpeg_path),
        "-y",
        "-i", str(video_path),
        "-vf", subtitle_filter,
        "-map", "0:v:0",
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(output_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Subtitle rendering failed:\n{result.stderr}"
        )

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("Subtitle output was not created correctly.")

    return output_path


def generate_subtitle_transcript(video_path, subtitle_language="Hindi"):
    """
    Generate transcript based on the selected subtitle language.

    Hindi  -> Original language transcription
    English -> English translation
    """

    from core.transcribe import transcribe_video

    if subtitle_language == "Hindi":
        transcript = transcribe_video(video_path, task="transcribe")

    elif subtitle_language == "English":
        transcript = transcribe_video(video_path, task="translate")

    else:
        raise ValueError("Unsupported subtitle language")

    return transcript


def generate_subtitles_for_video(
    video_path,
    subtitle_language="Hindi",
    output_srt_path=None,
):
    """
    Generate subtitles for a video based on selected language.

    Hindi   -> Original-language transcription
    English -> English translation

    Returns the generated SRT file path.
    """

    from pathlib import Path
    from core.transcribe import transcribe_video, save_transcript

    video_path = Path(video_path)

    print(f"Generating {subtitle_language} subtitles...")

    # Step 1: Generate transcript
    transcript = generate_subtitle_transcript(
        video_path,
        subtitle_language,
    )

    # Step 2: Save transcript JSON
    transcript_path = (
        video_path.parent
        / f"{video_path.stem}_{subtitle_language.lower()}_transcript.json"
    )

    save_transcript(
        transcript,
        transcript_path,
    )

    # Step 3: Convert transcript to SRT
    if output_srt_path is None:

        output_srt_path = (
            video_path.parent
            / f"{video_path.stem}_{subtitle_language.lower()}.srt"
        )

    srt_path = save_srt(
        transcript,
        output_srt_path,
    )

    print(f"Subtitles generated successfully: {srt_path}")

    return srt_path


def get_final_video(
    clean_video_path,
    aspect_ratio,
    subtitles_enabled=False,
    subtitle_language="Hindi",
):
    """
    Return the final video path.

    Subtitles OFF:
        Return clean video.

    Subtitles ON:
        Generate subtitles if needed.
        Burn subtitles if needed.
        Return subtitled video.

    Existing generated files are reused.
    """

    from pathlib import Path

    clean_video_path = Path(clean_video_path)

    if not clean_video_path.exists():
        raise FileNotFoundError(
            f"Clean video not found: {clean_video_path}"
        )

    # --------------------------------------------------
    # SUBTITLES OFF
    # --------------------------------------------------

    if not subtitles_enabled:
        print("Subtitles OFF. Returning clean video.")

        return clean_video_path

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    if subtitle_language not in ("Hindi", "English"):
        raise ValueError(
            "Subtitle language must be Hindi or English."
        )

    if aspect_ratio not in ("9:16", "16:9"):
        raise ValueError(
            "Aspect ratio must be '9:16' or '16:9'."
        )

    # --------------------------------------------------
    # OUTPUT FILENAMES
    # --------------------------------------------------

    language_suffix = subtitle_language.lower()

    subtitled_video_path = (
        clean_video_path.parent
        / f"{clean_video_path.stem}_{language_suffix}_subtitled.mp4"
    )

    subtitle_path = (
        clean_video_path.parent
        / f"{clean_video_path.stem}_{language_suffix}.srt"
    )

    # --------------------------------------------------
    # REUSE EXISTING SUBTITLED VIDEO
    # --------------------------------------------------

    if (
        subtitled_video_path.exists()
        and subtitled_video_path.stat().st_size > 0
    ):

        print("Existing subtitled video found.")

        return subtitled_video_path

    # --------------------------------------------------
    # GENERATE SRT IF NEEDED
    # --------------------------------------------------

    if not subtitle_path.exists():

        print("Subtitle file not found. Generating subtitles...")

        subtitle_path = generate_subtitles_for_video(
            video_path=clean_video_path,
            subtitle_language=subtitle_language,
            output_srt_path=subtitle_path,
        )

    # --------------------------------------------------
    # BURN SUBTITLES
    # --------------------------------------------------

    print("Burning subtitles into video...")

    final_video_path = burn_subtitles(
        video_path=clean_video_path,
        subtitle_path=subtitle_path,
        aspect_ratio=aspect_ratio,
        output_path=subtitled_video_path,
    )

    print("Final video ready.")

    return final_video_path