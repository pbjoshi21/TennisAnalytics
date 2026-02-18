import json
import re
from pathlib import Path

from google import genai

from src.config import MODEL_NAME, get_gemini_client
from src.prompts import (
    TENNIS_HIGHLIGHT_PROMPT,
    VALID_CONFIDENCE_LEVELS,
    VALID_EVENT_TYPES,
)


def _strip_markdown_fences(text: str) -> str:
    """Remove ```json ... ``` wrappers that Gemini sometimes adds."""
    stripped = text.strip()
    stripped = re.sub(r"^```(?:json)?\s*\n?", "", stripped)
    stripped = re.sub(r"\n?```\s*$", "", stripped)
    return stripped.strip()


def _validate_events(raw_events: list[dict]) -> list[dict]:
    """Normalise and lightly validate each event dict."""
    cleaned: list[dict] = []
    for evt in raw_events:
        event_type = str(evt.get("event_type", "")).lower().strip()
        confidence = str(evt.get("confidence", "")).lower().strip()

        cleaned.append(
            {
                "timestamp": str(evt.get("timestamp", "00:00")),
                "event_type": event_type if event_type in VALID_EVENT_TYPES else event_type,
                "player": str(evt.get("player", "unknown")),
                "description": str(evt.get("description", "")),
                "confidence": confidence if confidence in VALID_CONFIDENCE_LEVELS else "low",
            }
        )
    return cleaned


def analyze_video(video_path: Path, client: genai.Client | None = None) -> list[dict]:
    """Upload a video to Gemini and return detected tennis highlights.

    Returns a list of dicts with keys:
        timestamp, event_type, player, description, confidence
    """
    if client is None:
        client = get_gemini_client()

    print(f"Uploading {video_path.name} to Gemini Files API...")
    uploaded_file = client.files.upload(file=str(video_path))
    print("Upload complete. Analysing video with Gemini...")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[uploaded_file, TENNIS_HIGHLIGHT_PROMPT],
    )

    raw_text = response.text or ""
    json_text = _strip_markdown_fences(raw_text)

    try:
        events = json.loads(json_text)
    except json.JSONDecodeError as exc:
        print(f"Warning: Failed to parse Gemini response as JSON: {exc}")
        print(f"Raw response:\n{raw_text}")
        return []

    if not isinstance(events, list):
        print("Warning: Gemini response was not a JSON array. Wrapping as single-item list.")
        events = [events]

    return _validate_events(events)
