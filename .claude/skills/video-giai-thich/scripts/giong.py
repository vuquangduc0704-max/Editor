"""Giọng đọc AI tiếng Việt miễn phí (Microsoft Edge TTS) + mốc thời gian từng chữ.

Dùng:  python giong.py kich_ban.json thu_muc_ra [--giong vi-VN-NamMinhNeural] [--toc +8%]
kich_ban.json: {"cau": [{"id": "c1", "chu": "Câu đọc...", "nghi": 0.35}, ...]}
  - "chu" là lời đọc (viết số theo cách muốn đọc: "19,7 ki-lô-mét").
  - "nghi": giây lặng sau câu (mặc định 0.3).
Ra: giong.wav (48 kHz) + moc.json: {"dai": giây, "cau": [{"id","s","e","chu","tu":[[s,e,"chữ"],...]}]}

Mốc từng chữ: Edge TTS tiếng Việt chỉ trả mốc theo câu → em đọc lại từng câu bằng faster-whisper (CPU) để lấy mốc chữ,
rồi khớp với chữ trong kịch bản (giữ đúng chính tả kịch bản). Không có whisper thì chia đều theo độ dài chữ.
Lưu ý: kịch bản được gửi lên dịch vụ của Microsoft để đọc.
"""
import argparse, asyncio, difflib, hashlib, json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

GIONG_NU, GIONG_NAM = "vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"


def _kho(chu, giong, ra):
    """Kho câu đã đọc được (theo nội dung + giọng) → chạy lại không phải xin dịch vụ lần nữa."""
    k = Path(ra).parent / "_kho"; k.mkdir(exist_ok=True)
    return k / (hashlib.md5(f"{giong}|{chu.strip()}".encode("utf-8")).hexdigest() + ".mp3")


async def _doc_truoc(ds, thu_muc, vong=5, song_song=4):
    """Đọc trước mọi câu song song; câu hỏng để vòng sau thử lại. ds = [(chữ, giọng)]."""
    for v in range(vong):
        con = [(c, g) for c, g in ds if not _kho(c, g, thu_muc / "x").exists()]
        if not con: break
        print(f"  doc truoc vong {v + 1}: con {len(con)} cau", file=sys.stderr, flush=True)
        sem = asyncio.Semaphore(song_song)
        async def mot(i, c, g):
            async with sem: await _doc_1(c, g, thu_muc / f"_truoc_{i}.mp3", 4)
        await asyncio.gather(*(mot(i, c, g) for i, (c, g) in enumerate(con)))


async def _doc_1(chu, giong, ra, lan_thu=6):
    import edge_tts
    goc = chu.strip(); kho = _kho(chu, giong, ra)
    if kho.exists(): shutil.copy(kho, ra); return True
    bien = [goc, goc.rstrip(",.;:") + ".", goc.rstrip(",.;:"), goc.replace(",", "") , "... " + goc]   # dịch vụ hay từ chối ngẫu nhiên → đổi nhẹ cách gửi
    for lan in range(lan_thu):
        try:
            await asyncio.wait_for(edge_tts.Communicate(bien[lan % len(bien)], giong).save(str(ra)), 25)
            if ra.exists() and ra.stat().st_size > 1000:
                shutil.copy(ra, kho); return True
        except Exception as e:
            print("  doc lai", lan + 1, type(e).__name__, file=sys.stderr)
        await asyncio.sleep(1.5 + 1.5 * lan)
    return False


async def _doc(chu, giong, toc, ra):
    """Dịch vụ miễn phí hay ngắt kết nối ngẫu nhiên (nhất là khi đặt 'rate') → đọc ở tốc độ gốc, chỉnh tốc bằng FFmpeg;
    đọc mãi không được thì tách câu theo dấu phẩy, đọc từng đoạn rồi nối."""
    tam = ra.with_suffix(".goc.mp3")
    if not await _doc_1(chu, giong, tam):
        phan = [p.strip() for p in re.split(r"(?<=[,;:])\s+", chu) if p.strip()]
        if len(phan) < 2:
            w = chu.split(); phan = [" ".join(w[:len(w) // 2]), " ".join(w[len(w) // 2:])]
        files = []
        for k, p in enumerate(phan):
            f = ra.with_suffix(f".p{k}.mp3")
            if not await _doc_1(p, giong, f, 8): raise RuntimeError("Edge TTS khong doc duoc: " + p[:40])
            w = f.with_suffix(".wav")   # cắt lặng 2 đầu từng đoạn rồi chừa nghỉ ngắn → nối liền, không hụt hơi giữa câu
            nghi = 0.18 if re.search(r"[,;:.]$", p) else 0.02
            cat = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", f"{cat},apad=pad_dur={nghi}", "-ar", "48000", "-ac", "1", str(w)], check=True)
            files.append(w)
        lst = ra.with_suffix(".txt"); lst.write_text("".join(f"file '{f.name}'\n" for f in files), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), str(tam)], check=True, cwd=ra.parent)
    m = re.match(r"([+-]\d+)%", toc or "+0%"); he_so = 1 + int(m.group(1)) / 100 if m else 1.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tam), "-af", f"atempo={he_so:.3f}", str(ra)], check=True)


def _sach(s):
    s = unicodedata.normalize("NFC", s.lower())
    return re.sub(r"[^\w]", "", s)


def _do_dai(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True)
    return float(r.stdout.strip())


_MO_HINH = None
def _whisper():
    global _MO_HINH
    if _MO_HINH is None:
        try:
            from faster_whisper import WhisperModel
            _MO_HINH = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8")
        except Exception as e:
            print("  (khong co faster-whisper -> chia deu theo do dai chu)", e, file=sys.stderr)
            _MO_HINH = False
    return _MO_HINH


def _moc_chu(wav, chu, dai):
    """Trả [[s, e, chữ_kịch_bản], ...] trong 1 câu."""
    tu = chu.split()
    m = _whisper()
    nghe = []
    if m:
        segs, _ = m.transcribe(str(wav), language="vi", word_timestamps=True, initial_prompt=chu)
        for s in segs:
            for w in s.words or []:
                for p in w.word.split():
                    nghe.append((w.start, w.end, p))
    if not nghe:                                   # chia đều theo số ký tự
        tong = sum(len(t) + 1 for t in tu); t0 = 0.05; out = []
        for t in tu:
            d = (dai - 0.1) * (len(t) + 1) / tong; out.append([round(t0, 3), round(t0 + d, 3), t]); t0 += d
        return out
    a = [_sach(t) for t in tu]; b = [_sach(x[2]) for x in nghe]
    moc = [None] * len(tu)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            moc[blk.a + k] = nghe[blk.b + k][:2]
    # chữ không khớp (số đọc khác chữ viết, ...) → nội suy giữa 2 mốc đã biết
    i = 0
    while i < len(tu):
        if moc[i] is not None:
            i += 1; continue
        j = i
        while j < len(tu) and moc[j] is None:
            j += 1
        s0 = moc[i - 1][1] if i > 0 else max(0.0, (moc[j][0] if j < len(tu) else dai) - 0.4 * (j - i))
        e0 = moc[j][0] if j < len(tu) else min(dai, s0 + 0.4 * (j - i))
        st = (e0 - s0) / (j - i)
        for k in range(i, j):
            moc[k] = (s0 + st * (k - i), s0 + st * (k - i + 1))
        i = j
    return [[round(s, 3), round(max(e, s + 0.05), 3), t] for (s, e), t in zip(moc, tu)]


def lam_giong(kich_ban, thu_muc, giong=GIONG_NAM, toc="+8%", lap=False):
    thu_muc = Path(thu_muc); tam = thu_muc / "_giong"; tam.mkdir(parents=True, exist_ok=True)
    kb = json.loads(Path(kich_ban).read_text(encoding="utf-8-sig")) if not isinstance(kich_ban, dict) else kich_ban
    asyncio.run(_doc_truoc([(c["chu"], c.get("giong", giong)) for c in kb["cau"]], tam))
    cau = kb["cau"]; ds = []; t = 0.25; out = []
    for i, c in enumerate(cau):
        mp3 = tam / f"{i:03d}_{c['id']}.mp3"; wav = mp3.with_suffix(".wav")
        tag = tam / f"{i:03d}_{c['id']}.txt"
        if lap or not wav.exists() or not tag.exists() or tag.read_text(encoding="utf-8") != f"{giong}|{toc}|{c['chu']}":
            asyncio.run(_doc(c["chu"], c.get("giong", giong), c.get("toc", toc), mp3))
            # cắt lặng đầu/cuối, 48 kHz mono
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af",
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                            "-ar", "48000", "-ac", "1", str(wav)], check=True)
            tag.write_text(f"{giong}|{toc}|{c['chu']}", encoding="utf-8")
            (tam / f"{i:03d}.moc.json").unlink(missing_ok=True)
        dai = _do_dai(wav)
        mf = tam / f"{i:03d}.moc.json"
        if mf.exists():
            tu = json.loads(mf.read_text(encoding="utf-8"))
        else:
            tu = _moc_chu(wav, c["chu"], dai); mf.write_text(json.dumps(tu, ensure_ascii=False), encoding="utf-8")
        out.append({"id": c["id"], "s": round(t, 3), "e": round(t + dai, 3), "chu": c["chu"],
                    "tu": [[round(t + a, 3), round(t + b, 3), w] for a, b, w in tu]})
        ds.append((wav, t)); t += dai + c.get("nghi", 0.3)
    tong = t + 0.4
    # ghép: mỗi câu đặt đúng mốc
    vao = []; loc = []
    for k, (w, s) in enumerate(ds):
        vao += ["-i", str(w)]; ms = int(s * 1000); loc.append(f"[{k}:a]adelay={ms}|{ms}[a{k}]")
    loc.append("".join(f"[a{k}]" for k in range(len(ds))) + f"amix=inputs={len(ds)}:normalize=0,apad,atrim=0:{tong:.3f}[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *vao, "-filter_complex", ";".join(loc), "-map", "[o]", "-ar", "48000", "-ac", "1",
                    str(thu_muc / "giong.wav")], check=True)
    moc = {"dai": round(tong, 3), "cau": out}
    (thu_muc / "moc.json").write_text(json.dumps(moc, ensure_ascii=False, indent=1), encoding="utf-8")
    return moc


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("kich_ban"); ap.add_argument("thu_muc")
    ap.add_argument("--giong", default=GIONG_NAM); ap.add_argument("--toc", default="+8%"); ap.add_argument("--lap", action="store_true")
    a = ap.parse_args()
    m = lam_giong(a.kich_ban, a.thu_muc, a.giong, a.toc, a.lap)
    print("Giong:", Path(a.thu_muc) / "giong.wav", f"{m['dai']:.1f}s,", len(m["cau"]), "cau")
