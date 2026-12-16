"""Phương án không có AI video: B = ảnh AI + máy quay ảo có chiều sâu (Depth-Anything V2); C = khung hình vẽ bằng lập trình (PIL) + máy quay ảo."""
from pathlib import Path
import cv2, numpy as np
from common import FONTS, ff

ROOM = {"day": ((214, 205, 190), (168, 150, 130), (236, 240, 244)), "night": ((58, 56, 70), (38, 34, 42), (24, 30, 52))}


def depth(bgr):
    """Bản đồ chiều sâu 0..1 (1 = gần). Không có model thì trả None → chỉ phóng/lia phẳng."""
    try:
        from transformers import pipeline
        from PIL import Image
        global _P
        if "_P" not in globals(): _P = pipeline("depth-estimation", "depth-anything/Depth-Anything-V2-Small-hf", device=-1)
        d = np.array(_P(Image.fromarray(bgr[:, :, ::-1]))["predicted_depth"]).squeeze().astype(np.float32)
        d = cv2.resize(d, (bgr.shape[1], bgr.shape[0])); d = (d - d.min()) / max(1e-6, d.max() - d.min()); return cv2.GaussianBlur(d, (0, 0), 9)
    except Exception as e:
        print("  (không dùng được model chiều sâu → lia phẳng)", type(e).__name__); return None


def animate(img, out, frames, fps, size, move="push", use_depth=True):
    W, H = size; s = max(W / img.shape[1], H / img.shape[0]) * 1.06
    im = cv2.resize(img, (round(img.shape[1] * s), round(img.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4); h, w = im.shape[:2]
    d = depth(im) if use_depth else None; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = w / 2, h / 2; buf = []
    for i in range(frames):
        u = i / max(1, frames - 1); z = 1 + .05 * u if move == "push" else 1.05 - .05 * u if move == "pull" else 1.02; px = (u - .5) * (16 if d is not None else 20) * (move == "sway") + (u - .5) * 8 * (d is not None)
        mx, my = (xx - W / 2) / z + cx, (yy - H / 2) / z + cy
        if d is not None: dd = cv2.remap(d, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .5; mx = mx + px * dd * 2; my = my + (z - 1.025) * 60 * dd * (my - cy) / H
        else: mx = mx + px
        buf.append(cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
    ff("-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out, stdin_bytes=np.stack(buf).tobytes())


def draw(shot, bible, scene, size):
    """LEVEL C: vẽ bối cảnh + bóng nhân vật phẳng. Là minh hoạ, không giả làm cảnh quay thật."""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = size; wall, floor, sky = ROOM[scene["time"]]; im = Image.new("RGB", (W, H), wall); d = ImageDraw.Draw(im); u = W / 1080
    d.rectangle([0, int(H * .7), W, H], fill=floor); wx, wy = int(W * .58), int(H * .14)
    d.rectangle([wx - 10, wy - 10, wx + int(300 * u) + 10, wy + int(420 * u) + 10], fill=tuple(int(c * .7) for c in wall)); d.rectangle([wx, wy, wx + int(300 * u), wy + int(420 * u)], fill=sky)
    d.line([wx + int(150 * u), wy, wx + int(150 * u), wy + int(420 * u)], fill=tuple(int(c * .7) for c in wall), width=max(3, int(8 * u)))
    if scene["location_key"] in ("living_room", "bedroom", "cafe"): d.rounded_rectangle([int(W * .08), int(H * .6), int(W * .92), int(H * .76)], int(40 * u), fill=tuple(int(c * .62) for c in wall))
    if shot["framing"] == "WIDE": lam = Image.new("RGB", (W, H), (0, 0, 0)); ImageDraw.Draw(lam).ellipse([int(W * .05), int(H * .3), int(W * .5), int(H * .62)], fill=(90, 66, 30)); im = Image.fromarray(np.clip(np.array(im).astype(int) + np.array(lam.filter(ImageFilter.GaussianBlur(120 * u))), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im); B = {c["id"]: c for c in bible["characters"]}; S = [B[c] for c in shot["subjects"]]; k = {"WIDE": .62, "TWO": .8, "OTS": 1.0, "ECU": 1.9, "CU": 1.55}.get(shot["framing"], 1.25) * u
    if shot["framing"] == "INSERT" or not S:
        d.rounded_rectangle([int(W * .36), int(H * .34), int(W * .64), int(H * .62)], int(36 * u), fill=(24, 24, 28)); d.rounded_rectangle([int(W * .38), int(H * .355), int(W * .62), int(H * .605)], int(24 * u), fill=(120, 150, 190)); return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    pos = [.5] if len(S) == 1 else [.3, .7]
    for c, x in zip(sorted(S, key=lambda c: c["screen_side"]), pos):
        cx, cy, R = int(W * x), int(H * (.42 if len(S) == 1 else .46)), int(110 * k); skin = (232, 190, 160) if scene["time"] == "day" else (186, 146, 122); f = c["gender"] == "female"; top = (196, 160, 130) if f else (92, 110, 130); dr = 1 if c["screen_side"] == "left" else -1
        back = shot["framing"] == "BACK" or (shot["framing"] == "OTS" and c["id"] == shot["speaker"])
        if f: d.rounded_rectangle([cx - int(R * 1.22), cy - int(R * 1.2), cx + int(R * 1.22), cy + int(R * 1.9)], int(R * .9), fill=(34, 26, 26))
        d.rounded_rectangle([cx - int(R * 1.9), cy + int(R * 1.35), cx + int(R * 1.9), H], int(R * .9), fill=top); d.rectangle([cx - int(R * .35), cy + int(R * .7), cx + int(R * .35), cy + int(R * 1.6)], fill=skin)
        d.ellipse([cx - R, cy - int(R * 1.12), cx + R, cy + int(R * 1.12)], fill=(34, 26, 26) if back else skin); d.pieslice([cx - int(R * 1.06), cy - int(R * 1.22), cx + int(R * 1.06), cy + int(R * .7)], 180, 360, fill=(34, 26, 26))
        if back: continue
        ex = int(R * .18) * dr; sad = shot["emotion"] in ("sad", "disappointed", "regretful"); ang = shot["emotion"] in ("angry", "frustrated")
        for sg in (-1, 1):
            a = cx + ex + sg * int(R * .38); t = int(R * .1); d.ellipse([a - t, cy - t, a + t, cy + t], fill=(30, 22, 22)); q = int(R * .1) * (1 if sad else -1 if ang else 0)
            d.line([a - int(R * .2), cy - int(R * .3) + (q if sg < 0 else -q), a + int(R * .2), cy - int(R * .3) + (-q if sg < 0 else q)], fill=(34, 26, 26), width=max(3, int(R * .07)))
        my = cy + int(R * .55); mw = int(R * .26); d.arc([cx + ex - mw, my - int(R * .1), cx + ex + mw, my + int(R * .2)], *((200, 340) if sad or ang else (20, 160)), fill=(120, 60, 56), width=max(3, int(R * .07)))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
