"""Soát khuôn mặt bằng OpenCV YuNet (dò mặt, MIT) + SFace (so mặt, Apache-2.0): đếm mặt, độ giống nhân vật, hướng nhìn."""
from pathlib import Path
import cv2, numpy as np
from common import hf_cache

_D = _R = None


def models():
    r = Path(hf_cache()); g = lambda repo, f: next(iter(sorted(r.glob(f"models--{repo.replace('/', '--')}/snapshots/*/{f}"))), None)
    return g("opencv/face_detection_yunet", "face_detection_yunet_2023mar.onnx"), g("opencv/face_recognition_sface", "face_recognition_sface_2021dec.onnx")


def _load():
    global _D, _R
    if _D is None:
        d, r = models()
        if not (d and r): raise RuntimeError("Thiếu model soát khuôn mặt: chạy drama.py setup")
        _D = cv2.FaceDetectorYN.create(str(d), "", (320, 320), .6, .3, 50); _R = cv2.FaceRecognizerSF.create(str(r), "")


def detect(bgr, min_size=.05):
    _load(); h, w = bgr.shape[:2]; k = 640 / max(h, w); im = cv2.resize(bgr, (round(w * k), round(h * k)))
    _D.setInputSize((im.shape[1], im.shape[0])); f = _D.detect(im)[1]
    if f is None: return []
    f = [np.concatenate([x[:14] / k, x[14:]]) for x in f if x[2] > min_size * im.shape[1]]
    return sorted(f, key=lambda x: -x[2] * x[3])


def embed(bgr, f): return _R.feature(_R.alignCrop(bgr, np.asarray(f, np.float32)))


def same(a, b): return float(_R.match(a, b, cv2.FaceRecognizerSF_FR_COSINE))


def yaw(f):
    """< 0: mặt quay về bên TRÁI khung; > 0: bên PHẢI (mũi lệch so với giữa hai mắt)."""
    ex = (f[4] + f[6]) / 2; return float((f[8] - ex) / max(abs(f[6] - f[4]), .12 * f[2]))


def crop(bgr, f, pad=.45):
    x, y, w, h = f[:4]; s = max(w, h) * (1 + 2 * pad); cx, cy = x + w / 2, y + h / 2; H, W = bgr.shape[:2]; s = min(s, W, H)
    a = int(np.clip(cx - s / 2, 0, W - s)); b = int(np.clip(cy - s / 2, 0, H - s)); return bgr[b:b + int(s), a:a + int(s)]
