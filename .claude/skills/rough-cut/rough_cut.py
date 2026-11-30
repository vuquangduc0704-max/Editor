"""Review and render landscape or portrait rough cuts with FFmpeg."""
import argparse
import json
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path

from overlays import read_overlays, video_filters

VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts", ".m2ts", ".mpeg", ".mpg"}
FPS = 30
OUTPUT_SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080)}
DEFAULT_ASPECT = "9:16"
VIDEO_ENCODING = ("-c:v", "libx264", "-preset", "fast", "-crf", "20",
                  "-profile:v", "high", "-level:v", "4.2")


def run(*arguments, cwd=None):
    result = subprocess.run(arguments, cwd=cwd, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"{arguments[0]} exited with {result.returncode}")
    return result


def probe(source):
    data = json.loads(run(
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=index,codec_type,duration:stream_disposition=attached_pic",
        "-of", "json", str(source),
    ).stdout)
    video = next((stream for stream in data["streams"] if stream["codec_type"] == "video"
                  and not stream.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise ValueError("Source needs a video stream.")
    duration = video.get("duration")
    if duration in (None, "N/A"):
        duration = data["format"]["duration"]
    duration = float(duration)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Source needs a finite, positive duration.")
    audio = next((stream["index"] for stream in data["streams"] if stream["codec_type"] == "audio"), None)
    return duration, video["index"], audio


def filename_order(path):
    parts = re.split(r"([0-9]+)", path.name.casefold())
    natural = tuple(int(part) if index % 2 else part for index, part in enumerate(parts))
    return natural, path.name


def source_files(source):
    if source.is_file():
        return [source]
    files = sorted((file for file in source.iterdir()
                    if file.is_file() and file.suffix.casefold() in VIDEO_EXTENSIONS), key=filename_order)
    if not files:
        raise ValueError(f"No supported video files in {source}.")
    return files


def inspect_clip(source, noise_db, min_silence):
    duration, _, audio = probe(source)
    silences = []
    if audio is not None:
        log = run(
            "ffmpeg", "-hide_banner", "-nostdin", "-i", str(source), "-map", f"0:{audio}",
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
    return {
        "source": source.name,
        "duration_seconds": duration,
        "has_audio": audio is not None,
        "silence_candidates_seconds": [pair for pair in silences if pair[1] > pair[0]],
    }


def analyze(source, output, noise_db, min_silence):
    reports = [inspect_clip(file, noise_db, min_silence) for file in source_files(source)]
    report = {"clips": reports} if source.is_dir() else reports[0]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(output)


def reviewed_clips(source, cuts_path):
    files = source_files(source)
    plan = json.loads(cuts_path.read_text(encoding="utf-8-sig"))
    if source.is_file() and "clips" not in plan:
        return files, [plan]
    clips = plan["clips"]
    if [clip["source"] for clip in clips] != [file.name for file in files]:
        raise ValueError("Include each discovered source exactly once in the filename order from analyze.")
    for clip in clips:
        if not isinstance(clip.get("review"), str) or not clip["review"].strip():
            raise ValueError(f"Record the timecode review for {clip['source']}.")
    return files, clips


def validated_segments(source, cuts_path):
    files, clips = reviewed_clips(source, cuts_path)
    segments = []
    for file, clip in zip(files, clips):
        duration, video, audio = probe(file)
        ranges = clip["keep"]
        if not isinstance(ranges, list):
            raise ValueError(f"{file.name}: keep must be a list of time ranges.")
        previous_end = 0
        for index, segment in enumerate(ranges, start=1):
            start = float(segment["start"])
            end = float(segment["end"])
            x = float(segment.get("crop_x", 0.5))
            y = float(segment.get("crop_y", 0.5))
            if not (0 <= start < end <= duration and end - start >= 1 / FPS - 1e-9
                    and 0 <= x <= 1 and 0 <= y <= 1):
                raise ValueError(f"{file.name}: invalid time range or crop in keep segment {index}.")
            if source.is_dir() and start < previous_end:
                raise ValueError(f"{file.name}: keep ranges must be chronological and may not overlap.")
            segments.append((file, video, audio, start, end, x, y))
            previous_end = end
    if not segments:
        raise ValueError("The plan must keep at least one segment.")
    return segments


def render_segment(segment, include_audio, target, size):
    file, video, audio, start, end, x, y = segment
    width, height = size
    length = f"{end - start:.9f}"
    inputs = ["-ss", str(start), "-i", str(file)]
    crop = f"crop='min(iw,ih*{width}/{height})':'min(ih,iw*{height}/{width})':'(iw-ow)*{x}':'(ih-oh)*{y}'"
    filters = f"{crop},scale={width}:{height},setsar=1,fps={FPS},format=yuv420p"
    audio_options = ["-an"]
    if include_audio:
        if audio is None:
            inputs.extend(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"])
        track = "1:a:0" if audio is None else f"0:{audio}"
        audio_options = ["-map", track, "-af", "aresample=48000:async=1:first_pts=0,apad",
                         "-ac", "2", "-c:a", "pcm_s16le", "-shortest"]
    run(
        "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", *inputs, "-map", f"0:{video}",
        "-t", length, "-vf", filters, *VIDEO_ENCODING, *audio_options, str(target),
    )
    probe(target)


def duration_of(segments):
    return sum(segment[4] - segment[3] for segment in segments)


def render(source, cuts_path, output, aspect=DEFAULT_ASPECT, overlays_path=None):
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Choose a new .mp4 output path.")
    segments = validated_segments(source, cuts_path)
    size = OUTPUT_SIZES[aspect]
    overlays = read_overlays(overlays_path, duration_of(segments), FPS) if overlays_path else None
    include_audio = any(segment[2] is not None for segment in segments)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        work = Path(folder)
        video_options = ["-c:v", "copy"]
        if overlays:
            filters = video_filters(overlays, work, size, FPS)
            if filters:
                graph = work / "overlays.ffgraph"
                graph.write_text(",".join(filters), encoding="ascii")
                video_options = ["-/filter:v", graph.name, *VIDEO_ENCODING]
        names = []
        for index, segment in enumerate(segments):
            name = f"segment-{index:06}.mkv"
            render_segment(segment, include_audio, work / name, size)
            names.append(name)
        concat = work / "segments.ffconcat"
        concat.write_text("ffconcat version 1.0\n" + "".join(f"file '{name}'\n" for name in names),
                          encoding="ascii")
        draft = work / "draft.mp4"
        audio_options = ["-map", "0:a:0", "-c:a", "aac", "-b:a", "160k"] if include_audio else []
        run(
            "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-f", "concat", "-safe", "1",
            "-i", concat.name, "-map", "0:v:0", *video_options, *audio_options,
            "-movflags", "+faststart", draft.name, cwd=work,
        )
        probe(draft)
        if os.name == "nt":
            draft.rename(output)
        else:
            output.hardlink_to(draft)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("analyze", "validate", "render"):
        command = commands.add_parser(name)
        command.add_argument("source", type=Path, help="Video file or directory of videos")
        if name != "validate":
            command.add_argument("output", type=Path)
        if name == "analyze":
            command.add_argument("--noise-db", type=float, default=-35)
            command.add_argument("--min-silence", type=float, default=0.45)
        else:
            command.add_argument("--cuts", required=True, type=Path)
            command.add_argument("--overlays", type=Path, help="Optional JSON with titles and video effects")
        if name == "render":
            command.add_argument("--aspect", choices=OUTPUT_SIZES, default=DEFAULT_ASPECT,
                                 help="Output aspect ratio (default: %(default)s)")

    args = parser.parse_args()
    try:
        source = args.source.resolve(strict=True)
        if args.command == "analyze":
            if not (math.isfinite(args.noise_db) and math.isfinite(args.min_silence) and args.min_silence > 0):
                raise ValueError("Provide finite silence settings and a positive minimum duration.")
            analyze(source, args.output.resolve(), args.noise_db, args.min_silence)
        elif args.command == "validate":
            segments = validated_segments(source, args.cuts)
            duration = duration_of(segments)
            if args.overlays:
                read_overlays(args.overlays, duration, FPS)
            print(f"Valid plan: {len(segments)} segment(s), {duration:.3f} seconds.")
        else:
            render(source, args.cuts, args.output.resolve(), args.aspect, args.overlays)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"rough-cut: {error}\n")


if __name__ == "__main__":
    main()
