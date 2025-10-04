"""Transcribe YouTube videos using Whisper."""
import json
import os
import pathlib
import shutil
import subprocess
from typing import List, Optional
from faster_whisper import WhisperModel


class WhisperTranscriber:
    """Transcribe audio from YouTube videos using Whisper."""

    AUDIO_FMT = "wav"
    AUDIO_QUALITY = "0"  # Best quality

    def __init__(self, model_size: str = "small"):
        """
        Initialize Whisper transcriber.

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large-v3)
        """
        self._ensure_ffmpeg()
        self.model_size = model_size
        self.model = None

    def _ensure_ffmpeg(self):
        """Check that ffmpeg is installed."""
        if shutil.which("ffmpeg") is None:
            raise RuntimeError(
                "ffmpeg is not installed or not in PATH. "
                "Install with: brew install ffmpeg (Mac) or apt-get install ffmpeg (Linux)"
            )

    def _download_audio(self, url: str, outdir: pathlib.Path) -> pathlib.Path:
        """
        Download audio from YouTube video.

        Args:
            url: YouTube video URL
            outdir: Output directory

        Returns:
            Path to downloaded audio file
        """
        outdir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "yt-dlp",
            "-f", "bestaudio",
            "-x", "--audio-format", self.AUDIO_FMT,
            "--audio-quality", self.AUDIO_QUALITY,
            "-o", str(outdir / "%(title)s.%(ext)s"),
            url
        ]

        subprocess.run(cmd, check=True, capture_output=True)

        # Find the downloaded audio file
        files = sorted(
            outdir.glob(f"*.{self.AUDIO_FMT}"),
            key=os.path.getmtime,
            reverse=True
        )

        if not files:
            raise RuntimeError("Failed to download audio.")

        return files[0]

    def _load_model(self) -> WhisperModel:
        """Load Whisper model."""
        # Detect if CUDA is available
        device = "cuda" if shutil.which("nvidia-smi") else "cpu"
        compute_type = "float16" if device == "cuda" else "float32"

        return WhisperModel(
            self.model_size,
            device=device,
            compute_type=compute_type
        )

    def _transcribe_audio(
        self,
        audio_path: pathlib.Path,
        lang: Optional[str] = "es"
    ) -> List[dict]:
        """
        Transcribe audio file.

        Args:
            audio_path: Path to audio file
            lang: Language code ('es', 'en', 'auto', etc.)

        Returns:
            List of segments with start, end, and text
        """
        if self.model is None:
            self.model = self._load_model()

        segments, info = self.model.transcribe(
            str(audio_path),
            language=None if lang == "auto" else lang,
            vad_filter=True,
            beam_size=5,
            word_timestamps=False
        )

        result = []
        for seg in segments:
            result.append({
                "start": seg.start,
                "end": seg.end,
                "text": seg.text.strip()
            })

        return result

    def _to_srt(self, segments: List[dict]) -> str:
        """Convert segments to SRT format."""
        def to_timestamp(sec: float) -> str:
            h = int(sec // 3600)
            m = int((sec % 3600) // 60)
            s = int(sec % 60)
            ms = int((sec - int(sec)) * 1000)
            return f"{h:02}:{m:02}:{s:02},{ms:03}"

        lines = []
        for i, seg in enumerate(segments, 1):
            lines.extend([
                str(i),
                f"{to_timestamp(seg['start'])} --> {to_timestamp(seg['end'])}",
                seg["text"],
                ""
            ])

        return "\n".join(lines)

    def _save_outputs(self, segments: List[dict], outdir: pathlib.Path):
        """Save transcription outputs."""
        outdir.mkdir(parents=True, exist_ok=True)

        # Save JSONL
        (outdir / "transcript.jsonl").write_text(
            "\n".join(json.dumps(s, ensure_ascii=False) for s in segments),
            encoding="utf-8"
        )

        # Save SRT
        (outdir / "transcript.srt").write_text(
            self._to_srt(segments),
            encoding="utf-8"
        )

    def transcribe(
        self,
        url: str,
        output_dir: pathlib.Path,
        lang: str = "es"
    ) -> pathlib.Path:
        """
        Transcribe YouTube video.

        Args:
            url: YouTube video URL
            output_dir: Directory to save transcription
            lang: Language code ('es', 'en', 'auto', etc.)

        Returns:
            Path to output directory
        """
        # Download audio
        audio_file = self._download_audio(url, output_dir)

        # Transcribe
        segments = self._transcribe_audio(audio_file, lang)

        # Save outputs
        self._save_outputs(segments, output_dir)

        return output_dir
