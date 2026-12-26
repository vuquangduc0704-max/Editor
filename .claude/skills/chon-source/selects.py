"""Compare candidate source intervals visually, then rank Claude's reviewed picks."""
import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def strip(path, start, end, aspect, x, y, dest):
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=duration:format=duration", "-of", "json", str(path)])
    meta = json.loads(probe)
    require(meta["streams"], f"No video: {path}")
    duration = float(meta["streams"][0].get("duration") or meta["format"]["duration"])
    require(end <= duration + .001, f"Out of bounds: {path} {end} > {duration}")
    w, h = (180, 320) if aspect == "9:16" else (320, 180)
    # Five evenly spaced samples in the actual target crop.
    vf = (f"fps={5/(end-start):.10f}:start_time=0:round=near,"
          f"scale={w}:{h}:force_original_aspect_ratio=increase,"
          f"crop={w}:{h}:(iw-ow)*{x}:(ih-oh)*{y},setsar=1,tile=5x1")
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(start),
                    "-t", str(end-start), "-i", str(path), "-an", "-vf", vf,
                    "-frames:v", "1", "-q:v", "2", str(dest)], check=True)
    require(dest.is_file() and dest.stat().st_size, f"No frames: {path}")


def select(plan, folder, review):
    aspect = plan["aspect"]
    require(aspect in ("9:16", "16:9") and plan["beats"], "Invalid aspect or empty beats")
    used, result = [], []
    previous = 0
    for i, beat in enumerate(plan["beats"], 1):
        at, length = beat["at"], beat["length"]
        require(number(at) and at >= previous and number(length) and length > 0
                and beat["line"].strip(), f"Invalid timeline at beat {i}")
        previous = at + length - 1e-6
        ranked, rejected = [], []
        for j, c in enumerate(beat["options"], 1):
            key = f"{i:03}-{j:02}"
            path = (folder / c["file"]).resolve()
            a, b = c["start"], c["end"]
            x, y = c.get("x", .5), c.get("y", .5)
            require(path.is_file() and all(number(n) for n in (a,b,x,y))
                    and 0 <= x <= 1 and 0 <= y <= 1 and a >= 0 and b > a, key)
            source = (str(path), path.stat().st_mtime_ns, a, b, x, y, aspect)
            tag = hashlib.sha256(repr(source).encode()).hexdigest()[:12]
            image = folder / f"review-{key}-{tag}.jpg"
            if not review:
                strip(path, a, b, aspect, x, y, image)
                print(key, image.name)
                continue
            require(image.is_file() and c["why"].strip(), f"Preview and explain {key}")
            if c["match"] is False or b-a+.001 < length:
                rejected.append([key, "mismatch" if not c["match"] else "too short"])
                continue
            scores = c["scores"]
            require(c["match"] is True and len(scores)==5 and all(
                type(n) is int and 0 <= n <= 5 for n in scores), f"Invalid ratings {key}")
            if min(scores[:3]) < 3 or scores[3] < 3:
                rejected.append([key, "weak evidence, framing, motion or image"])
                continue
            if any(p == path and a < stop and b > begin for p, begin, stop in used):
                rejected.append([key, "repeated interval"])
                continue
            score = sum(n*w for n,w in zip(scores, (8,4,3,3,2)))
            ranked.append(dict(id=key, score=score, **{k:c[k] for k in
                          ("file","start","end","why")}, x=x, y=y))
        if review:
            ranked.sort(key=lambda r: -r["score"])
            best = ranked[0] if ranked else None
            if best:
                used.append(((folder/best["file"]).resolve(), best["start"], best["end"]))
            result.append(dict(at=at, length=length, line=beat["line"], pick=best,
                               alternatives=ranked[1:3], excluded=rejected))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["preview","rank"])
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    picks = select(plan, args.plan.parent, args.mode == "rank")
    if picks:
        args.plan.with_suffix(".picks.json").write_text(json.dumps(
            dict(aspect=plan["aspect"], beats=picks), ensure_ascii=False, indent=2),
            encoding="utf-8")
