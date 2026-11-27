import argparse
import re
import shutil
import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    sys.exit("yt-dlp is not installed. Run: pip install -U yt-dlp")

CLIP_PATTERN = re.compile(
    r"^https?://(www\.)?(clips\.twitch\.tv/[\w-]+|twitch\.tv/[\w]+/clip/[\w-]+)",
    re.IGNORECASE,
)


def is_clip_url(url: str) -> bool:
    return bool(CLIP_PATTERN.match(url.strip()))


def download_clip(url: str, out_dir: str = "clips") -> Path:
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    options = {
        # Best quality up to 1080p; falls back to the best available.
        "format": "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best",
        "format_sort": ["res:1080", "fps"],
        "merge_output_format": "mp4",
        "outtmpl": str(out_path / "%(uploader)s - %(title).80s [%(id)s].%(ext)s"),
        "noplaylist": True,
        "retries": 15,
        "fragment_retries": 15,
        "file_access_retries": 5,
        "socket_timeout": 30,
        "retry_sleep_functions": {"http": lambda n: min(2 * n, 20)},
        "restrictfilenames": False,
        "quiet": False,
        "no_warnings": False,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        file_path = Path(ydl.prepare_filename(info)).with_suffix(".mp4")

    height = info.get("height")
    if height and height < 1080:
        print(f"Note: the source clip is only {height}p, so 1080p wasn't available.")

    return file_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Download a Twitch clip in 1080p.")
    parser.add_argument("url", nargs="?", help="Twitch clip URL")
    parser.add_argument("-o", "--output", default="clips", help="Output folder (default: clips)")
    args = parser.parse_args()

    url = (args.url or input("Paste the Twitch clip URL: ")).strip().strip('"')

    if not is_clip_url(url):
        sys.exit("That doesn't look like a Twitch clip URL.")

    if shutil.which("ffmpeg") is None:
        print("Warning: ffmpeg not found. Install it for best results.")

    try:
        saved = download_clip(url, args.output)
    except yt_dlp.utils.DownloadError as err:
        sys.exit(f"Download failed: {err}\nTry updating: pip install -U yt-dlp")

    print(f"\nSaved to: {saved.resolve()}")


if __name__ == "__main__":
    main()