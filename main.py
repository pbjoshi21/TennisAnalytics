import argparse
import sys

from src.analyzer import analyze_video
from src.clipper import create_highlight_reel
from src.config import DEFAULT_PADDING_SECONDS, RESULTS_DIR, check_ffmpeg
from src.exporter import save_csv, save_json
from src.loaders.local_loader import LocalVideoLoader


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Tennis Analytics PoC — detect highlights from video using Gemini 1.5 Pro",
    )
    parser.add_argument(
        "--video",
        required=True,
        help="Filename of the MP4 in data/videos/",
    )
    parser.add_argument(
        "--format",
        choices=["json", "csv", "both"],
        default="both",
        dest="output_format",
        help="Output format for the structured results (default: both)",
    )
    parser.add_argument(
        "--padding",
        type=int,
        default=DEFAULT_PADDING_SECONDS,
        help=f"Seconds of context before/after each event (default: {DEFAULT_PADDING_SECONDS})",
    )
    parser.add_argument(
        "--no-video",
        action="store_true",
        help="Skip highlight reel video generation",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if not args.no_video and not check_ffmpeg():
        print(
            "Warning: ffmpeg not found on PATH. "
            "Highlight reel will be skipped.\n"
            "Install ffmpeg or use --no-video to suppress this warning."
        )

    loader = LocalVideoLoader()
    try:
        video_path = loader.get_video_path(args.video)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  Tennis Analytics — Analysing {video_path.name}")
    print(f"{'='*60}\n")

    events = analyze_video(video_path)

    if not events:
        print("No highlights detected.")
        sys.exit(0)

    print(f"\nDetected {len(events)} highlight(s):\n")
    for i, evt in enumerate(events, 1):
        print(
            f"  {i:>3}. [{evt['timestamp']}] {evt['event_type'].upper():<14} "
            f"{evt['description'][:60]}  (confidence: {evt['confidence']})"
        )
    print()

    if args.output_format in ("json", "both"):
        save_json(events, args.video)
    if args.output_format in ("csv", "both"):
        save_csv(events, args.video)

    if not args.no_video:
        reel_path = RESULTS_DIR / f"{video_path.stem}_highlights.mp4"
        create_highlight_reel(
            source_video=video_path,
            events=events,
            output_path=reel_path,
            padding_seconds=args.padding,
        )

    print(f"\nDone. Results saved to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
