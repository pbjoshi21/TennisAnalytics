from abc import ABC, abstractmethod
from pathlib import Path


class BaseVideoLoader(ABC):
    @abstractmethod
    def get_video_path(self, identifier: str) -> Path:
        """Return a local file path to the video, downloading if needed."""
        ...
