"""Plan and render a single-source vertical rough cut with FFmpeg."""
import argparse
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path


def run(*arguments):
    result = subprocess.run(arguments, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"{arguments[0]} exited with {result.returncode}")
    return result


def probe(source):
    data = json.loads(run(
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name",
        "-of", "json", str(source),
    ).stdout)
    duration = float(data["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Source needs a finite, positive duration.")
    kinds = {stream["codec_type"] for stream in data["streams"]}
    if "video" not in kinds:
        raise ValueError("Source needs a video stream.")
    return duration, "audio" in kinds


def analyze(source, output, noise_db, min_silence):
    duration, has_audio = probe(source)
    silences = []
    if has_audio:
        log = run(
            "ffmpeg", "-hide_banner", "-nostdin", "-i", str(source), "-map", "0:a:0",
            "-af", f"silencedetect=n={noise_db}dB:d={min_silence}", "-f", "null", "-",
        ).stderr
        start = None
        for event, seconds in re.findall(r"silence_(start|end): (-?\d+(?:\.\d+)?)", log):
            timestamp = max(0, min(duration, float(seconds)))
            if event == "start":
                start = timestamp
            elif start is not None and timestamp > start:
                silences.append([round(start, 3), round(timestamp, 3)])
                start = None
        if start is not None and duration > start:
            silences.append([round(start, 3), round(duration, 3)])
    report = {
        "source": source.name,
        "duration_seconds": duration,
        "has_audio": has_audio,
        "silence_candidates_seconds": silences,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(output)


def render(source, cuts_path, output):
    duration, has_audio = probe(source)
    cuts = json.loads(cuts_path.read_text(encoding="utf-8-sig"))
    segments = cuts["keep"]
    if not isinstance(segments, list) or not segments:
        raise ValueError("Provide at least one approved keep segment.")
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Choose a new .mp4 output path.")

    filters = []
    inputs = []
    for index, segment in enumerate(segments):
        start = float(segment["start"])
        end = float(segment["end"])
        x = float(segment.get("crop_x", 0.5))
        y = float(segment.get("crop_y", 0.5))
        if not (0 <= start < end <= duration and 0 <= x <= 1 and 0 <= y <= 1):
            raise ValueError(f"Invalid time range or crop position in segment {index + 1}.")
        crop = f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'(iw-ow)*{x}':'(ih-oh)*{y}'"
        filters.append(
            f"[{index}:v:0]{crop},scale=1080:1920,setsar=1,fps=30,format=yuv420p[v{index}]"
        )
        if has_audio:
            filters.append(f"[{index}:a:0]aresample=48000[a{index}]")
        inputs.extend(["-ss", str(start), "-t", str(end - start), "-i", str(source)])

    streams = "".join(f"[v{i}]" + (f"[a{i}]" if has_audio else "") for i in range(len(segments)))
    filters.append(
        f"{streams}concat=n={len(segments)}:v=1:a={int(has_audio)}[video]"
        + ("[audio]" if has_audio else "")
    )
    audio_options = ["-map", "[audio]", "-c:a", "aac", "-b:a", "160k"] if has_audio else []
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        draft = Path(folder) / "draft.mp4"
        run(
            "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", *inputs,
            "-filter_complex", ";".join(filters), "-map", "[video]", *audio_options,
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-movflags", "+faststart",
            str(draft),
        )
        probe(draft)
        output.hardlink_to(draft)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("analyze", "render"):
        command = commands.add_parser(name)
        command.add_argument("source", type=Path)
        command.add_argument("output", type=Path)
        if name == "analyze":
            command.add_argument("--noise-db", type=float, default=-35)
            command.add_argument("--min-silence", type=float, default=0.45)
        else:
            command.add_argument("--cuts", required=True, type=Path)

    args = parser.parse_args()
    try:
        source = args.source.resolve(strict=True)
        output = args.output.resolve()
        if args.command == "analyze":
            if not (math.isfinite(args.noise_db) and math.isfinite(args.min_silence) and args.min_silence > 0):
                raise ValueError("Provide finite silence settings and a positive minimum duration.")
            analyze(source, output, args.noise_db, args.min_silence)
        else:
            render(source, args.cuts, output)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"rough-cut: {error}\n")


if __name__ == "__main__":
    main()
