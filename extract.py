#!/usr/bin/env python3
"""
YouTube Video Extraction Tool
Extracts frames and transcripts from YouTube videos.
"""
import argparse
import pathlib
import subprocess
import sys
from rich import print
from rich.console import Console

from modules.subtitles import SubtitleExtractor
from modules.whisper_transcribe import WhisperTranscriber
from modules.frame_extractor import FrameExtractor
from match_frames_captions import match_frames_to_captions

console = Console()


def get_video_id(url: str) -> str:
    """Extract video ID from YouTube URL using yt-dlp."""
    try:
        video_id = subprocess.check_output(
            ["yt-dlp", "--get-id", url],
            text=True,
            stderr=subprocess.DEVNULL
        ).strip()
        return video_id
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to extract video ID: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract frames and transcripts from YouTube videos"
    )
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument(
        "-o", "--output",
        default="./output",
        help="Output directory (default: ./output)"
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=1.0,
        help="Frames per second to extract (default: 1.0)"
    )
    parser.add_argument(
        "--no-subtitles",
        action="store_true",
        help="Skip subtitle extraction from YouTube"
    )
    parser.add_argument(
        "--no-whisper",
        action="store_true",
        help="Skip Whisper transcription"
    )
    parser.add_argument(
        "--no-frames",
        action="store_true",
        help="Skip frame extraction"
    )
    parser.add_argument(
        "--whisper-model",
        default="small",
        choices=["tiny", "base", "small", "medium", "large-v3"],
        help="Whisper model size (default: small)"
    )
    parser.add_argument(
        "--lang",
        default="es",
        help="Language for transcription (default: es, use 'auto' for auto-detection)"
    )

    args = parser.parse_args()

    # Get video ID and create output directory structure
    video_id = get_video_id(args.url)
    output_dir = pathlib.Path(args.output) / video_id
    output_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"[bold cyan]Processing:[/bold cyan] {args.url}")
    console.print(f"[bold cyan]Output directory:[/bold cyan] {output_dir}\n")

    subtitles_dir = output_dir / "subtitles"
    transcript_dir = output_dir / "transcript"
    frames_dir = output_dir / "frames"

    # Extract subtitles from YouTube (if available)
    if not args.no_subtitles:
        console.print("[bold yellow]Step 1:[/bold yellow] Extracting YouTube subtitles...")
        sub_extractor = SubtitleExtractor()
        success = sub_extractor.extract(args.url, subtitles_dir, lang=args.lang)
        if success:
            console.print("[green]✓[/green] YouTube subtitles extracted\n")
        else:
            console.print("[yellow]![/yellow] No YouTube subtitles available\n")

    # Transcribe with Whisper (fallback or forced)
    if not args.no_whisper:
        console.print("[bold yellow]Step 2:[/bold yellow] Transcribing audio with Whisper...")
        whisper = WhisperTranscriber(model_size=args.whisper_model)
        whisper.transcribe(args.url, transcript_dir, lang=args.lang)
        console.print("[green]✓[/green] Whisper transcription complete\n")

    # Extract frames
    if not args.no_frames:
        console.print("[bold yellow]Step 3:[/bold yellow] Extracting video frames...")
        frame_ext = FrameExtractor()
        frame_ext.extract(args.url, frames_dir, fps=args.fps)
        console.print("[green]✓[/green] Frame extraction complete\n")

        captions_path = subtitles_dir / "captions.jsonl"
        fallback_path = transcript_dir / "transcript.jsonl"
        if captions_path.exists() or fallback_path.exists():
            console.print("[bold yellow]Step 4:[/bold yellow] Matching frames with captions...")
            try:
                match_path = match_frames_to_captions(
                    frames_dir=frames_dir,
                    captions_path=captions_path,
                    fallback_path=fallback_path,
                    fps=args.fps,
                    output_path=output_dir / "frame_captions.jsonl",
                )
            except ValueError as exc:
                console.print(f"[yellow]![/yellow] Skipping frame-caption alignment: {exc}\n")
            else:
                console.print(f"[green]✓[/green] Frame-caption mapping saved to: {match_path}\n")
        else:
            console.print("[yellow]![/yellow] Skipping frame-caption alignment: no captions or transcripts available\n")

    console.print(f"[bold green]Done![/bold green] All outputs saved to: {output_dir}")


if __name__ == "__main__":
    main()
