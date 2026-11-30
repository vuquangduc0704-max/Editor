"""Build local FFmpeg filters for text and effects on the edited timeline."""
import json
import math
import os
import re
import shutil
from pathlib import Path

TITLE_STYLES = {
    "hook": (78, "0xFFE05A", 6, False),
    "label": (59, "white", 4, True),
    "subtitle": (54, "white", 4, False),
}
POSITIONS = {"top": 0.20, "center": 0.48, "bottom": 0.76}
ANIMATIONS = {"none", "fade", "slide-up", "pop"}
EFFECTS = {"flash": (0.20, 0.40), "monochrome": (1.0, 1.0), "push-in": (0.12, 0.25)}


def number(value, label):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number.")
    return float(value)


def read_overlays(path, duration, fps):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.keys() - {"titles", "effects"}:
        raise ValueError("Overlay JSON must contain titles and/or effects.")
    result = {}
    for group in ("titles", "effects"):
        cues = data.get(group, [])
        if not isinstance(cues, list):
            raise ValueError(f"{group} must be a list.")
        prepared = []
        for index, cue in enumerate(cues, start=1):
            label = f"{group}[{index}]"
            if not isinstance(cue, dict):
                raise ValueError(f"{label} must be an object.")
            start = number(cue["start"], f"{label}.start")
            end = number(cue["end"], f"{label}.end")
            if not (0 <= start < end <= duration + 1e-6 and end - start + 1e-6 >= 1 / fps):
                raise ValueError(f"{label} must span at least one frame within the edited timeline ({duration:.3f}s).")
            if group == "titles":
                text = cue.get("text")
                style = cue.get("style", "label")
                position = cue.get("position", "bottom")
                animation = cue.get("animation", "fade")
                color = cue.get("color")
                if not isinstance(text, str) or not text.strip() or "\0" in text:
                    raise ValueError(f"{label} needs nonempty text without NUL characters.")
                if style not in TITLE_STYLES or position not in POSITIONS or animation not in ANIMATIONS:
                    raise ValueError(f"{label} has an unsupported style, position or animation.")
                if color is not None and (not isinstance(color, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", color)):
                    raise ValueError(f"{label}.color must be #RRGGBB.")
                prepared.append((start, end, text, style, position, animation, color))
            else:
                effect = cue.get("type")
                if effect not in EFFECTS:
                    raise ValueError(f"{label} has an unsupported effect type.")
                default, maximum = EFFECTS[effect]
                strength = number(cue.get("strength", default), f"{label}.strength")
                if not 0 < strength <= maximum:
                    raise ValueError(f"{label}.strength must be greater than 0 and at most {maximum}.")
                prepared.append((start, end, effect, strength))
        result[group] = prepared
    return result


def font_path():
    windows_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    for path in (windows_fonts / "arialbd.ttf", windows_fonts / "segoeuib.ttf",
                 Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if path.is_file():
            return path
    raise ValueError("No supported title font found. Install Arial Bold, Segoe UI Bold or DejaVu Sans Bold.")


def title_filter(cue, textfile, width):
    start, end, text, style, position, animation, custom_color = cue
    textfile.write_text(text, encoding="utf-8")
    fontsize, color, border, box = TITLE_STYLES[style]
    longest_line = max(len(line) for line in text.splitlines())
    fontsize = max(1, min(fontsize, int(width * 0.84 / (0.72 * longest_line))))
    if custom_color:
        color = "0x" + custom_color[1:]
    y = f"h*{POSITIONS[position]}-text_h/2"
    ramp = min(0.28, (end - start) / 3)
    fade = f"clip(min((t-{start})/{ramp},({end}-t)/{ramp}),0,1)"
    alpha = fade if animation != "none" else "1"
    if animation == "slide-up":
        y += f"+54*(1-clip((t-{start})/{ramp},0,1))"
    if animation == "pop":
        fontsize = f"{fontsize}*(0.76+0.24*clip((t-{start})/{ramp},0,1))"
    return (
        f"drawtext=fontfile=overlay-font.ttf:textfile={textfile.name}:expansion=none:"
        f"fontsize='{fontsize}':fontcolor={color}:borderw={border}:bordercolor=black:"
        f"box={int(box)}:boxcolor=black@0.62:boxborderw=16:line_spacing=10:text_align=C:"
        f"x='(w-text_w)/2':y='{y}':alpha='{alpha}':enable='gte(t,{start})*lt(t,{end})'"
    )


def pulse(time, start, end):
    return f"sin(PI*clip(({time}-{start})/{end - start},0,1))"


def video_filters(overlays, work, size, fps):
    filters = []
    zoom = []
    for start, end, effect, strength in overlays["effects"]:
        if effect == "push-in":
            zoom.append(f"{strength}*{pulse(f'on/{fps}', start, end)}")
        elif effect == "flash":
            filters.append(f"eq=brightness='{strength}*{pulse('t', start, end)}':eval=frame")
        else:
            filters.append(f"hue=s={1 - strength}:enable='gte(t,{start})*lt(t,{end})'")
    if zoom:
        width, height = size
        expression = "+".join(zoom)
        filters.insert(0, (
            f"zoompan=z='1+min(0.25,{expression})':x='iw/2-iw/zoom/2':"
            f"y='ih/2-ih/zoom/2':d=1:s={width}x{height}:fps={fps}"
        ))
    if overlays["titles"]:
        shutil.copyfile(font_path(), work / "overlay-font.ttf")
        for index, cue in enumerate(overlays["titles"]):
            filters.append(title_filter(cue, work / f"title-{index:04}.txt", size[0]))
    return filters
