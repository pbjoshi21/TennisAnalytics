import csv
import json
from datetime import datetime
from pathlib import Path

from src.config import RESULTS_DIR

FIELD_NAMES = ["timestamp", "event_type", "player", "description", "confidence"]


def _output_stem(video_name: str) -> str:
    base = Path(video_name).stem
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{base}_{now}"


def save_json(events: list[dict], video_name: str, output_dir: Path | None = None) -> Path:
    output_dir = output_dir or RESULTS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    path = output_dir / f"{_output_stem(video_name)}.json"
    path.write_text(json.dumps(events, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"JSON results saved to {path}")
    return path


def save_csv(events: list[dict], video_name: str, output_dir: Path | None = None) -> Path:
    output_dir = output_dir or RESULTS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    path = output_dir / f"{_output_stem(video_name)}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELD_NAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(events)
    print(f"CSV results saved to {path}")
    return path
