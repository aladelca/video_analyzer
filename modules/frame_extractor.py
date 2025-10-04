"""Extract frames from YouTube videos."""
import os
import pathlib
import shutil
import subprocess
from typing import Optional


class FrameExtractor:
    """Extract frames from YouTube videos."""

    def __init__(self):
        self._ensure_ffmpeg()

    def _ensure_ffmpeg(self):
        """Check that ffmpeg is installed."""
        if shutil.which("ffmpeg") is None:
            raise RuntimeError(
                "ffmpeg is not installed or not in PATH. "
                "Install with: brew install ffmpeg (Mac) or apt-get install ffmpeg (Linux)"
            )

    def _download_video(self, url: str, outdir: pathlib.Path) -> pathlib.Path:
        """
        Download video from YouTube.

        Args:
            url: YouTube video URL
            outdir: Output directory

        Returns:
            Path to downloaded video file
        """
        outdir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "yt-dlp",
            "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "-o", str(outdir / "video.%(ext)s"),
            url
        ]

        subprocess.run(cmd, check=True, capture_output=True)

        # Find the downloaded video file
        files = sorted(
            outdir.glob("video.*"),
            key=os.path.getmtime,
            reverse=True
        )

        if not files:
            raise RuntimeError("Failed to download video.")

        return files[0]

    def _extract_frames_ffmpeg(
        self,
        video_path: pathlib.Path,
        output_dir: pathlib.Path,
        fps: float = 1.0
    ):
        """
        Extract frames using ffmpeg.

        Args:
            video_path: Path to video file
            output_dir: Directory to save frames
            fps: Frames per second to extract
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        # Output pattern: frame_0001.jpg, frame_0002.jpg, etc.
        output_pattern = str(output_dir / "frame_%04d.jpg")

        cmd = [
            "ffmpeg",
            "-i", str(video_path),
            "-vf", f"fps={fps}",
            "-q:v", "2",  # Quality (2 is high quality for JPEG)
            output_pattern
        ]

        subprocess.run(cmd, check=True, capture_output=True)

    def extract(
        self,
        url: str,
        output_dir: pathlib.Path,
        fps: float = 1.0,
        keep_video: bool = False
    ) -> pathlib.Path:
        """
        Extract frames from YouTube video.

        Args:
            url: YouTube video URL
            output_dir: Directory to save frames
            fps: Frames per second to extract (default: 1.0)
            keep_video: Whether to keep the downloaded video file

        Returns:
            Path to output directory
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        # Create temporary directory for video download
        temp_dir = output_dir / "_temp_video"
        temp_dir.mkdir(exist_ok=True)

        try:
            # Download video
            video_file = self._download_video(url, temp_dir)

            # Extract frames
            self._extract_frames_ffmpeg(video_file, output_dir, fps)

            # Optionally keep the video file
            if keep_video:
                shutil.move(str(video_file), str(output_dir / video_file.name))

        finally:
            # Clean up temporary directory
            if temp_dir.exists():
                shutil.rmtree(temp_dir)

        # Create metadata file
        frame_count = len(list(output_dir.glob("frame_*.jpg")))
        metadata = output_dir / "metadata.txt"
        metadata.write_text(
            f"URL: {url}\n"
            f"FPS: {fps}\n"
            f"Total frames: {frame_count}\n"
        )

        return output_dir
