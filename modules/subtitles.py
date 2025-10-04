"""Extract subtitles from YouTube videos."""
import json
import pathlib
import subprocess
from typing import Optional, List, Tuple
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled


class SubtitleExtractor:
    """Extract official subtitles from YouTube videos."""

    def __init__(self):
        pass

    def _get_video_id(self, url: str) -> str:
        """Extract video ID from YouTube URL using yt-dlp."""
        try:
            vid = subprocess.check_output(
                ["yt-dlp", "--get-id", url],
                text=True,
                stderr=subprocess.DEVNULL
            ).strip()
            return vid
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Failed to extract video ID: {e}")

    def _fetch_subtitles(
        self,
        video_id: str,
        lang_pref: Tuple[str, ...] = ("es", "es-419", "en")
    ) -> Optional[List[dict]]:
        """Fetch subtitles with language preference."""
        try:
            api = YouTubeTranscriptApi()

            # Try each preferred language
            for code in lang_pref:
                try:
                    transcript = api.fetch(video_id, languages=[code])
                    return transcript.to_raw_data()
                except Exception:
                    continue

            # If no preferred language found, try without language filter
            return api.fetch(video_id).to_raw_data()

        except (NoTranscriptFound, TranscriptsDisabled):
            return None

    def _save_jsonlines(self, chunks: List[dict], outpath: pathlib.Path):
        """Save subtitles in JSON Lines format."""
        # Convert transcript snippets to dictionaries
        data = [{"text": c["text"], "start": c["start"], "duration": c["duration"]} for c in chunks]
        outpath.write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in data),
            encoding="utf-8"
        )

    def _save_srt(self, chunks: List[dict], outpath: pathlib.Path):
        """Save subtitles in SRT format."""
        def to_timestamp(seconds: float) -> str:
            h = int(seconds // 3600)
            m = int((seconds % 3600) // 60)
            s = int(seconds % 60)
            ms = int((seconds - int(seconds)) * 1000)
            return f"{h:02}:{m:02}:{s:02},{ms:03}"

        lines = []
        for i, chunk in enumerate(chunks, 1):
            start = to_timestamp(chunk["start"])
            end = to_timestamp(chunk["start"] + chunk.get("duration", 0))
            lines.extend([
                str(i),
                f"{start} --> {end}",
                chunk["text"],
                ""
            ])

        outpath.write_text("\n".join(lines), encoding="utf-8")

    def extract(
        self,
        url: str,
        output_dir: pathlib.Path,
        lang: str = "es"
    ) -> bool:
        """
        Extract subtitles from YouTube video.

        Args:
            url: YouTube video URL
            output_dir: Directory to save subtitles
            lang: Preferred language code

        Returns:
            True if subtitles were found and extracted, False otherwise
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        video_id = self._get_video_id(url)
        lang_pref = (lang, "es", "es-419", "en") if lang != "es" else ("es", "es-419", "en")

        chunks = self._fetch_subtitles(video_id, lang_pref)

        if chunks is None:
            return False

        self._save_jsonlines(chunks, output_dir / "captions.jsonl")
        self._save_srt(chunks, output_dir / "captions.srt")

        return True
