#!/usr/bin/env python3
"""Match extracted frames with caption text using timestamps."""
import argparse
import json
from pathlib import Path
from typing import Iterable, List, Optional


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Attach captions to extracted video frames using frame timestamps."
    )
    parser.add_argument(
        "--frames-dir",
        type=Path,
        default=Path("output/frames"),
        help="Directory containing extracted frames and metadata.txt."
    )
    parser.add_argument(
        "--captions",
        type=Path,
        default=Path("output/subtitles/captions.jsonl"),
        help="JSONL file with caption segments (falls back to transcript if missing)."
    )
    parser.add_argument(
        "--fallback",
        type=Path,
        default=Path("output/transcript/transcript.jsonl"),
        help="Optional JSONL file used if --captions is not found or empty."
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=None,
        help="Frames per second used during extraction (reads metadata.txt when omitted)."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/frame_captions.jsonl"),
        help="Output JSON lines file with frame -> caption matches."
    )
    return parser.parse_args()


def load_segments(path: Path) -> List[dict]:
    if not path.exists():
        return []

    segments: List[dict] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            raw = json.loads(line)
            text = raw.get("text", "").strip()
            if not text:
                continue

            start = float(raw.get("start", 0))
            if "end" in raw and raw["end"] is not None:
                end = float(raw["end"])
            else:
                duration = raw.get("duration")
                end = start + float(duration) if duration is not None else start

            segments.append({"start": start, "end": end, "text": text})

    segments.sort(key=lambda seg: seg["start"])
    return segments


def detect_fps(frames_dir: Path) -> Optional[float]:
    meta_path = frames_dir / "metadata.txt"
    if not meta_path.exists():
        return None

    for line in meta_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("FPS:"):
            try:
                return float(line.split("FPS:", 1)[1].strip())
            except ValueError:
                return None
    return None


def frame_timestamp(index: int, fps: float) -> float:
    return (index - 1) / fps if fps else 0.0


def generate_records(
    frames: Iterable[Path],
    segments: List[dict],
    fps: float
) -> Iterable[dict]:
    seg_index = 0
    total_segments = len(segments)

    for idx, frame_path in enumerate(frames, start=1):
        ts = frame_timestamp(idx, fps)
        text = ""
        seg_start = None
        seg_end = None

        while seg_index + 1 < total_segments and segments[seg_index + 1]["start"] <= ts:
            seg_index += 1

        if total_segments:
            segment = segments[seg_index]
            seg_start = segment["start"]
            seg_end = segment["end"]
            if seg_start <= ts <= seg_end:
                text = segment["text"]

        yield {
            "frame": frame_path.name,
            "timestamp": ts,
            "segment_start": seg_start,
            "segment_end": seg_end,
            "text": text,
        }


def match_frames_to_captions(
    frames_dir: Path,
    captions_path: Path,
    fallback_path: Path,
    fps: Optional[float] = None,
    output_path: Path = Path("output/frame_captions.jsonl")
) -> Path:
    frames_dir = Path(frames_dir)
    captions_path = Path(captions_path)
    fallback_path = Path(fallback_path)
    output_path = Path(output_path)

    if fps is None:
        fps = detect_fps(frames_dir)
    if fps is None or fps <= 0:
        raise ValueError("Could not determine FPS. Provide --fps explicitly or ensure metadata.txt contains FPS.")

    segments = load_segments(captions_path)
    if not segments:
        segments = load_segments(fallback_path)
    if not segments:
        raise ValueError("No caption segments available. Provide a valid --captions file or fallback transcript.")

    frames = sorted(frames_dir.glob("frame_*.jpg"))
    if not frames:
        raise ValueError("No frames found in the frames directory.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as handle:
        for record in generate_records(frames, segments, fps):
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    return output_path


def main():
    args = parse_args()
    try:
        output_path = match_frames_to_captions(
            frames_dir=args.frames_dir,
            captions_path=args.captions,
            fallback_path=args.fallback,
            fps=args.fps,
            output_path=args.output,
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    print(output_path)


if __name__ == "__main__":
    main()
