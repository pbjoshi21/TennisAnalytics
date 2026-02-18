import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
VIDEOS_DIR = DATA_DIR / "videos"
RESULTS_DIR = DATA_DIR / "results"

MODEL_NAME = "gemini-1.5-pro"
DEFAULT_PADDING_SECONDS = 5


def get_gemini_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key or api_key == "your-gemini-api-key-here":
        raise RuntimeError(
            "GEMINI_API_KEY is not set. "
            "Add your key to the .env file in the project root."
        )
    return genai.Client(api_key=api_key)


def check_ffmpeg() -> bool:
    """Return True if ffmpeg is available on PATH."""
    return shutil.which("ffmpeg") is not None
