from pathlib import Path

from src.config import VIDEOS_DIR
from src.loaders.base import BaseVideoLoader

SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi"}


class LocalVideoLoader(BaseVideoLoader):
    """Loads video files from the local data/videos/ directory."""

    def __init__(self, videos_dir: Path | None = None):
        self._videos_dir = videos_dir or VIDEOS_DIR

    def get_video_path(self, identifier: str) -> Path:
        path = self._videos_dir / identifier

        if not path.exists():
            raise FileNotFoundError(
                f"Video file not found: {path}\n"
                f"Place your MP4 files in {self._videos_dir}"
            )

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type '{path.suffix}'. "
                f"Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            )

        return path
