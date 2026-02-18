import subprocess
import tempfile
from pathlib import Path

from src.config import check_ffmpeg


def _timestamp_to_seconds(ts: str) -> float:
    """Convert 'MM:SS' or 'HH:MM:SS' to total seconds."""
    parts = ts.strip().split(":")
    parts = [float(p) for p in parts]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return 0.0


def _get_video_duration(video_path: Path) -> float:
    """Probe the video duration in seconds using ffprobe."""
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ],
        capture_output=True,
        text=True,
    )
    try:
        return float(result.stdout.strip())
    except (ValueError, AttributeError):
        return 0.0


def _merge_intervals(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Merge overlapping (start, end) intervals."""
    if not intervals:
        return []
    sorted_iv = sorted(intervals)
    merged = [sorted_iv[0]]
    for start, end in sorted_iv[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def create_highlight_reel(
    source_video: Path,
    events: list[dict],
    output_path: Path,
    padding_seconds: int = 5,
) -> Path | None:
    """Create a single highlight reel MP4 from detected events.

    Returns the output path on success, or None if no segments were produced.
    """
    if not check_ffmpeg():
        print(
            "Error: ffmpeg is not installed or not on PATH.\n"
            "Install it with: winget install ffmpeg  (Windows)\n"
            "Or download from https://ffmpeg.org"
        )
        return None

    if not events:
        print("No events to clip — skipping highlight reel.")
        return None

    duration = _get_video_duration(source_video)
    if duration <= 0:
        print("Warning: Could not determine video duration. Clips may be inaccurate.")
        duration = float("inf")

    intervals: list[tuple[float, float]] = []
    for evt in events:
        centre = _timestamp_to_seconds(evt.get("timestamp", "0:00"))
        start = max(0.0, centre - padding_seconds)
        end = min(duration, centre + padding_seconds)
        if start < end:
            intervals.append((start, end))

    merged = _merge_intervals(intervals)
    if not merged:
        print("No valid time intervals — skipping highlight reel.")
        return None

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        segment_paths: list[Path] = []

        for idx, (start, end) in enumerate(merged):
            seg_path = tmp / f"seg_{idx:03d}.mp4"
            cmd = [
                "ffmpeg", "-y",
                "-ss", f"{start:.3f}",
                "-to", f"{end:.3f}",
                "-i", str(source_video),
                "-c", "copy",
                "-avoid_negative_ts", "make_zero",
                str(seg_path),
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            segment_paths.append(seg_path)

        concat_file = tmp / "concat.txt"
        concat_file.write_text(
            "\n".join(f"file '{seg}'" for seg in segment_paths),
            encoding="utf-8",
        )

        concat_cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            str(output_path),
        ]
        subprocess.run(concat_cmd, capture_output=True, check=True)

    print(f"Highlight reel saved to {output_path}")
    return output_path
