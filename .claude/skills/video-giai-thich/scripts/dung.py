"""Xuất video: vẽ khung song song nhiều tiến trình → FFmpeg H.264 + giọng + nhạc nền (hạ dưới lời) + chuẩn âm -14 LUFS.

Dùng trong file dựng (vd. demo_c.py):
    def ve_khung(t): ... return khung uint8 HxWx3 (RGB)
    if __name__ == "__main__":
        import dung; dung.xuat(__file__, "ve_khung", dai=62.0, ra="out.mp4", giong="giong.wav", nhac="nhac.mp3")
Mỗi tiến trình tự import lại file dựng (nên code nặng phải nằm trong hàm/biến lười, không chạy lúc import).
"""
import importlib.util, multiprocessing as mp, os, subprocess, sys, time
from pathlib import Path
import numpy as np

W, H = 1080, 1920
_F = None


def _nap(path, ten):
    global _F
    spec = importlib.util.spec_from_file_location("_file_dung", path); m = importlib.util.module_from_spec(spec)
    sys.modules["_file_dung"] = m; spec.loader.exec_module(m); _F = getattr(m, ten)


def _ve(i_t):
    i, t = i_t
    fr = _F(t)
    return i, np.ascontiguousarray(np.clip(fr, 0, 255).astype(np.uint8)).tobytes()


def xuat(path, ten, dai, ra, giong=None, nhac=None, fps=30, so_tien_trinh=None, nhac_db=-21, tu=0.0, den=None, crf=17):
    ra = Path(ra); ra.parent.mkdir(parents=True, exist_ok=True)
    den = dai if den is None else den
    n0, n1 = int(round(tu * fps)), int(round(den * fps))
    hinh = ra.with_suffix(".hinh.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", str(hinh)], stdin=subprocess.PIPE)
    k = so_tien_trinh or max(1, (os.cpu_count() or 4) - 2)
    t0 = time.time(); viec = [(i, i / fps) for i in range(n0, n1)]
    with mp.get_context("spawn").Pool(k, initializer=_nap, initargs=(str(path), ten)) as pool:
        for j, (i, b) in enumerate(pool.imap(_ve, viec, chunksize=4)):
            p.stdin.write(b)
            if j % (fps * 5) == 0:
                dt = time.time() - t0; print(f"  khung {j}/{len(viec)}  {dt:.0f}s", flush=True)
    p.stdin.close(); assert p.wait() == 0
    tron_tieng(hinh, ra, giong, nhac, tu, den, nhac_db)
    hinh.unlink(missing_ok=True)
    print("Xong:", ra, f"{time.time() - t0:.0f}s")
    return ra


def tron_tieng(hinh, ra, giong=None, nhac=None, tu=0.0, den=None, nhac_db=-21):
    """Ghép hình + giọng + nhạc nền (nén theo giọng: nhạc tự hạ khi có lời) + chuẩn -14 LUFS."""
    if den is None:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(hinh)], capture_output=True, text=True)
        den = tu + float(r.stdout.strip())
    vao = ["-i", str(hinh)]; loc = []; so = 1; g = m = None
    if giong:
        vao += ["-ss", f"{tu:.3f}", "-i", str(giong)]; g = so; so += 1
    if nhac:
        vao += ["-stream_loop", "-1", "-i", str(nhac)]; m = so; so += 1
    if g is None and m is None:
        Path(hinh).replace(ra); return
    if g is not None:
        loc.append(f"[{g}:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[g][gs]")
    if m is not None:
        loc.append(f"[{m}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={nhac_db}dB,"
                   f"afade=t=out:st={max(0, den - tu - 2.5):.2f}:d=2.5[m]")
    if g is not None and m is not None:
        loc += ["[m][gs]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md]", "[g][md]amix=inputs=2:normalize=0[mx]"]
    elif g is not None:
        loc.append("[gs]anullsink;[g]anull[mx]")
    else:
        loc.append("[m]anull[mx]")
    loc.append("[mx]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *vao, "-filter_complex", ";".join(loc), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{den - tu:.3f}", "-movflags", "+faststart", str(ra)], check=True)