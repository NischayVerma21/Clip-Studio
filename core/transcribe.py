
from pathlib import Path
import subprocess
import json

import config
from faster_whisper import WhisperModel


# ============================================================
# CLIP STUDIO - TRANSCRIPTION
# ============================================================

_model = None


# ------------------------------------------------------------
# 1. LOAD WHISPER MODEL
# ------------------------------------------------------------

def load_whisper_model():
    """
    Load Faster-Whisper model only once.

    Uses configuration from config.py.
    """

    global _model

    if _model is None:
        print("Loading Faster-Whisper model...")

        _model = WhisperModel(
            config.WHISPER_MODEL,
            device=config.WHISPER_DEVICE,
            compute_type=config.WHISPER_COMPUTE_TYPE,
        )

        print("Whisper model loaded successfully!")

    return _model


# ------------------------------------------------------------
# 2. EXTRACT AUDIO FROM VIDEO
# ------------------------------------------------------------

def extract_audio(video_path, output_path=None):
    """
    Extract audio from a video file.

    Converts audio to:
    - WAV
    - 16 kHz
    - Mono

    Returns the extracted audio file path.
    """

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(
            f"Video file not found: {video_path}"
        )

    if output_path is None:
        output_path = config.TEMP_DIR / f"{video_path.stem}.wav"

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    command = [
        str(config.FFMPEG_PATH),
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        str(config.AUDIO_CHANNELS),
        "-ar",
        str(config.AUDIO_SAMPLE_RATE),
        "-c:a",
        "pcm_s16le",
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
            f"Audio extraction failed:\n{error.stderr}"
        ) from error

    if not output_path.exists():
        raise RuntimeError(
            "Audio extraction failed. Output file was not created."
        )

    if output_path.stat().st_size == 0:
        raise RuntimeError(
            "Extracted audio file is empty."
        )

    return output_path


# ------------------------------------------------------------
# 3. TRANSCRIBE / TRANSLATE AUDIO
# ------------------------------------------------------------

def transcribe_audio(
    audio_path,
    language=None,
    task="transcribe",
):
    """
    Process audio using Faster-Whisper.

    Parameters
    ----------
    audio_path:
        Path to the audio file.

    language:
        None = Automatically detect language
        Hindi = Hindi transcription
        English = English transcription
        Both = Automatic language detection

    task:
        transcribe = Convert speech into text in its original language
        translate = Translate speech into English

    Returns
    -------
    Dictionary containing:
        language
        language_probability
        segments
    """

    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError(
            f"Audio file not found: {audio_path}"
        )

    # Convert user-friendly language names
    language_mapping = {
        "Hindi": "hi",
        "English": "en",
        "Both": None,
        "Auto": None,
    }

    if language in language_mapping:
        language = language_mapping[language]

    # Validate task
    supported_tasks = ["transcribe", "translate"]

    if task not in supported_tasks:
        raise ValueError(
            "Task must be either 'transcribe' or 'translate'."
        )

    model = load_whisper_model()

    if task == "translate":
        print("Starting English translation...")

    else:
        print("Starting transcription...")

    segments, info = model.transcribe(
        str(audio_path),
        language=language,
        task=task,
        beam_size=5,
        vad_filter=True,
    )

    transcript_segments = []

    for segment in segments:

        transcript_segments.append({
            "start": round(segment.start, 3),
            "end": round(segment.end, 3),
            "text": segment.text.strip(),
        })

    transcript = {
        "language": info.language,
        "language_probability": round(
            info.language_probability,
            4,
        ),
        "task": task,
        "segments": transcript_segments,
    }

    if task == "translate":
        print("English translation completed!")

    else:
        print("Transcription completed!")

    return transcript


# ------------------------------------------------------------
# 4. TRANSCRIBE VIDEO
# ------------------------------------------------------------

def transcribe_video(
    video_path,
    language=None,
    task="transcribe",
):
    """
    Extract audio from video and process it.

    Supports:
        - Original-language transcription
        - English translation

    Returns the transcript dictionary.
    """

    video_path = Path(video_path)

    print(f"Processing video: {video_path.name}")

    audio_path = extract_audio(video_path)

    transcript = transcribe_audio(
        audio_path,
        language=language,
        task=task,
    )

    return transcript


# ------------------------------------------------------------
# 5. SAVE TRANSCRIPT AS JSON
# ------------------------------------------------------------

def save_transcript(
    transcript,
    output_path=None,
    video_path=None,
):
    """
    Save transcript to a JSON file.
    """

    if output_path is None:

        if video_path is not None:
            video_path = Path(video_path)

            output_path = (
                config.CLIPS_DIR
                / f"{video_path.stem}_transcript.json"
            )

        else:
            output_path = (
                config.TEMP_DIR
                / "transcript.json"
            )

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            transcript,
            file,
            ensure_ascii=False,
            indent=4,
        )

    return output_path
