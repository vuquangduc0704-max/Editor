"""Giọng trước, hình sau: mỗi câu thoại một WAV 48 kHz, đo thật bằng FFprobe, kèm mốc từng chữ (faster-whisper)."""
from common import CFG, duration, dump, ff, load, sha

# tốc độ, cao độ (nửa cung), âm lượng (dB), nghỉ thêm sau câu (s). Edge TTS không có nút cảm xúc → chỉ gợi sắc thái, không thay diễn viên.
DIRECT = dict(normal=(1.0, 0, 0, 0), happy=(1.04, .5, 0, 0), confused=(.96, .3, -.5, .15), frustrated=(1.05, .2, 1, 0), angry=(1.08, -.2, 2, .1),
              disappointed=(.93, -.4, -1, .3), sad=(.90, -.5, -2, .45), regretful=(.90, -.5, -1.5, .4), calm=(.95, -.2, -.5, .2))


def breathe(wav, words, pauses):
    """Chèn quãng lặng thật giữa câu: [["cụm từ đứng sau quãng lặng", giây]]. Cắt ở chỗ nhỏ tiếng nhất trước cụm đó → trả mốc chữ mới."""
    import numpy as np
    from scipy.io import wavfile
    from motion_story import norm
    sr, x = wavfile.read(wav); assert x.dtype == np.int16; x = x / 32768; words = [list(w) for w in words]
    for cum, sec in pauses:
        key = norm(cum); W = [" ".join(norm(w[2])) for w in words]; i = next((i for i in range(1, len(W)) if W[i:i + len(key)] == key), None)
        if i is None: raise ValueError(f"voice.pauses: không thấy “{cum}”")
        a, b = words[i - 1][1] - .10, words[i][0] + .08; a, b = int(max(0, min(a, b - .12)) * sr), int(b * sr); n = int(.02 * sr); seg = np.convolve(x[a:b] ** 2, np.ones(n) / n, "same"); k = a + int(seg.argmin()); f = int(.012 * sr); l, r = x[:k].copy(), x[k:].copy()
        l[-f:] *= np.linspace(1, 0, f); r[:f] *= np.linspace(0, 1, f); x = np.concatenate([l, np.zeros(int(sec * sr)), r]); words[i - 1][1] = min(words[i - 1][1], k / sr)
        for w in words[i:]: w[0] = round(max(w[0], k / sr) + sec, 3); w[1] = round(w[1] + sec, 3)
    wavfile.write(wav, sr, (np.clip(x, -1, 1) * 32767).astype(np.int16)); return words


# giọng phim motion: rõ, khô, không rè. Cắt ù 80 Hz, bớt đục 280 Hz, thêm độ rõ 3,4 kHz + hơi sáng 7,5 kHz, khử xì; chỉ nhân mức, KHÔNG loudnorm động, KHÔNG kéo giãn bằng rubberband
CLEAR = "highpass=f=80,equalizer=f=280:t=q:w=1.1:g=-2.5,equalizer=f=3400:t=q:w=0.9:g=4,treble=g=4:f=6500,deesser=i=0.3:m=0.4:f=0.5,acompressor=threshold=0.05:ratio=2.5:attack=12:release=180:knee=6,acompressor=threshold=0.09:ratio=4:attack=3:release=110:knee=4"


def native(text, name, tempo, semi, out):
    """Tốc độ và cao độ do chính máy đọc tạo ra (sạch hơn kéo giãn bằng phần mềm). Dịch vụ từ chối mãi → None."""
    import asyncio, edge_tts
    rate = f"{round((tempo - 1) * 100):+d}%"; hz = f"{round((2 ** (semi / 12) - 1) * (125 if 'NamMinh' in name else 220)):+d}Hz"

    async def go():
        for k in range(10):
            try:
                await asyncio.wait_for(edge_tts.Communicate(text, name, rate=rate, pitch=hz).save(str(out)), 25)
                if out.stat().st_size > 1000: return True
            except Exception: pass
            await asyncio.sleep(1 + k)
        return False
    return asyncio.run(go())


def tighten(wav, cap=.16):
    """Rút mọi quãng lặng trong câu về tối đa cap giây; quãng nghỉ diễn xuất do đạo diễn chèn lại bằng `pauses`."""
    import numpy as np
    from scipy.io import wavfile
    sr, x = wavfile.read(wav); n = sr // 100; e = np.abs(x[: len(x) // n * n].reshape(-1, n).astype(float)).max(1) < 32768 * 10 ** (-40 / 20); keep = np.ones(len(x), bool); i = 0
    while i < len(e):
        j = i
        while j < len(e) and e[j]: j += 1
        if j - i > cap * 100: m = int(cap * 50); keep[(i + m) * n:(j - m) * n] = False
        i = max(j, i + 1)
    wavfile.write(wav, sr, x[keep])


def build(prj):
    act = (load(prj.p("input", "motion.json"), {}) or {}).get("voice", {}) if prj.mode == "motion" else {}      # đạo diễn giọng: {id: {tempo, pauses}}
    M = prj.mode == "motion"; nen = CLEAR if M else ""
    import giong
    if not CFG["ALLOW_CLOUD_TTS"]: raise RuntimeError("BLOCKED: ALLOW_CLOUD_TTS=false và máy không có TTS tiếng Việt chạy tại chỗ")
    b = prj.bible; vo = {c["id"]: c["voice"] for c in b["characters"]} | {"NARRATOR": b["narrator"]["voice"]}
    els = [e for s in prj.script["scenes"] for e in s["elements"] if e["type"] != "action"]
    d = prj.p("assets", "voices"); raw = d / "_raw"; raw.mkdir(parents=True, exist_ok=True); out = {}
    if not M: giong.asyncio.run(giong._doc_truoc([(e["text"], vo[e["character_id"]]["name"]) for e in els], raw))
    for e in els:
        v = vo[e["character_id"]]; t, p, g, rest = DIRECT[e["emotion"]]; p += v["pitch"]; A = act.get(e["id"], {}); t = A.get("tempo", t); P = A.get("pauses", [])
        key = sha(e["text"], v, DIRECT[e["emotion"]], *([nen] if nen else []), *([t, P] if A else [])); wav = d / f"{e['id']}.wav"; side = d / f"{e['id']}.json"; old = load(side, {})
        if not (wav.exists() and old.get("key") == key):
            mp3 = raw / f"{e['id']}.mp3"; ok = M and native(e["text"], v["name"], t, p, mp3)
            if not ok: giong.asyncio.run(giong._doc(e["text"], v["name"], "+0%", mp3)); M and prj.log("  !!", e["id"], "dịch vụ không nhận tốc độ → atempo")
            cut = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
            if M:
                ff("-i", mp3, "-af", f"{cut},{'' if ok else f'atempo={t},'}aresample=48000:resampler=soxr:precision=28,{CLEAR}", "-ar", "48000", "-ac", "1", wav)
                import tron_nhac as tn
                x = tn.load(wav); k = 10 ** ((-20 + .4 * g - tn.integrated(x)) / 20); k = min(k, .89 / abs(x).max()); tn.save(wav, x * k); ff("-i", wav, "-ac", "1", "-c:a", "pcm_s16le", wav.with_suffix(".m.wav")); wav.with_suffix(".m.wav").replace(wav); tighten(wav)
            else: ff("-i", mp3, "-af", f"{cut},rubberband=tempo={t}:pitch={2 ** (p / 12):.5f}:formant=preserved,loudnorm=I=-20:TP=-3:LRA=7,"
               f"volume={g}dB,apad=pad_dur=0.06", "-ar", "48000", "-ac", "1", wav)
            n = duration(wav); w = giong._moc_chu(wav, e["text"], n); w = breathe(wav, w, P) if P else w; n = duration(wav); old = dict(key=key, words=w); dump(side, old)
            prj.log("  giọng", e["id"], f"{n:.2f}s", e["emotion"])
        out[e["id"]] = dict(file=prj.rel(wav), duration=round(duration(wav), 3), words=old["words"], rest=rest, voice=v["name"], tempo=t, pitch=round(p, 2))
        prj.manifest(wav, type="voice", source_url="Microsoft Edge TTS (edge-tts)", author=v["name"], license="Giọng máy tổng hợp, dịch vụ Microsoft",
                     restrictions="Kịch bản được gửi lên Microsoft để đọc; giọng không clone người thật", ai=True)
    dump(d / "voice.json", out)
