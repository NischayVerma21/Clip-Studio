# ============================================================
# CLIP STUDIO - TIMESTAMP UTILITIES
# ============================================================


def timestamp_to_seconds(timestamp: str) -> int:
    """
    Convert a timestamp into seconds.

    Supported formats:
        SS
        MM:SS
        HH:MM:SS

    Examples:
        "90"       -> 90
        "01:30"    -> 90
        "01:15:20" -> 4520
    """

    if not isinstance(timestamp, str):
        raise ValueError("Timestamp must be a string.")

    timestamp = timestamp.strip()

    if not timestamp:
        raise ValueError("Timestamp cannot be empty.")

    parts = timestamp.split(":")

    # Only allow 1, 2, or 3 components
    if len(parts) not in (1, 2, 3):
        raise ValueError("Invalid timestamp format.")

    # All components must contain digits only
    if not all(part.isdigit() for part in parts):
        raise ValueError("Timestamp must contain only numbers.")

    parts = [int(part) for part in parts]

    # SS format
    if len(parts) == 1:
        seconds = parts[0]

    # MM:SS format
    elif len(parts) == 2:
        minutes, seconds_part = parts

        if seconds_part >= 60:
            raise ValueError("Seconds must be between 0 and 59.")

        seconds = minutes * 60 + seconds_part

    # HH:MM:SS format
    else:
        hours, minutes, seconds_part = parts

        if minutes >= 60:
            raise ValueError("Minutes must be between 0 and 59.")

        if seconds_part >= 60:
            raise ValueError("Seconds must be between 0 and 59.")

        seconds = (
            hours * 3600
            + minutes * 60
            + seconds_part
        )

    return seconds


def seconds_to_timestamp(total_seconds: int) -> str:
    """
    Convert seconds into HH:MM:SS format.

    Example:
        4520 -> "01:15:20"
    """

    if not isinstance(total_seconds, (int, float)):
        raise ValueError("Seconds must be a number.")

    if total_seconds < 0:
        raise ValueError("Seconds cannot be negative.")

    total_seconds = int(total_seconds)

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def validate_clip_timestamps(
    start_timestamp: str,
    end_timestamp: str
) -> tuple[int, int]:
    """
    Validate start and end timestamps.

    Returns:
        (start_seconds, end_seconds)

    Raises:
        ValueError if timestamps are invalid
        or end time is not greater than start time.
    """

    start_seconds = timestamp_to_seconds(start_timestamp)
    end_seconds = timestamp_to_seconds(end_timestamp)

    if end_seconds <= start_seconds:
        raise ValueError("End timestamp must be greater than start timestamp.")

    return start_seconds, end_seconds