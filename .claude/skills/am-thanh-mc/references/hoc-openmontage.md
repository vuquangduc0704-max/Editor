# Học từ OpenMontage — kỹ thuật âm thanh (11/12/2026)

Rút từ thư viện OpenMontage có sẵn trong repo (`OpenMontage/`, chỉ ĐỌC, không sửa, không chạy công cụ gọi API trả phí).
Chỉ ghi điều **chưa có** trong `SKILL.md` / `quy-trinh-am-thanh.md` và dùng được cho clip MC ô tô 9:16 / 16:9.
**Luật hiện có của skill (và luật anh đã chốt trong sổ giao thức) THẮNG** — chỗ vênh chỉ ghi chú ở dòng "So với luật đang có".
Đường dẫn nguồn tính từ `OpenMontage/`.

---

## A. Trộn nhạc dưới giọng

### A1. Mức nhạc / SFX so giọng (bảng tham chiếu)
- **Kỹ thuật:** đặt mức từng lớp theo giọng: thoại đỉnh -12…-6 dB; nhạc khi nói thấp hơn thoại **18–20 dB**; SFX thường -18…-12 dB
  (thấp hơn thoại tối thiểu 6 dB); impact/hit chốt số liệu -12…-6 dB; mix tổng không chạm 0 dB, chừa ≥ 6 dB headroom trước master.
- **Vì sao:** W3C (tiếp cận người nghe kém) yêu cầu nền thấp hơn lời ≥ 20 dB; BBC khuyên hạ thêm **4 dB** so với chỗ mình thấy "vừa"
  (tai người trộn quen bài nên luôn để nhạc to quá).
- **Cách thử:** bắt đầu từ -20 dB dưới giọng, nâng từng **1 dB**; video nhiều thông tin/khó hiểu thì cho duck sâu tới **22 dB**.
- **Nguồn:** `skills/creative/sound-design.md` (Quick Reference, Audio Ducking Levels).
- **So với luật đang có:** bảng độ to của skill đã ghi "nhạc dưới giọng 18–22 LU" → trùng, giữ nguyên. Mẹo BBC "-4 dB" và "nâng từng 1 dB từ -20" là bổ sung cách thử.

### A2. Duck nhạc theo giọng (sidechain) — thông số OpenMontage
- **Kỹ thuật:** `sidechaincompress=threshold=0.02:ratio=9:attack=200:release=500:level_sc=1:mix=0.9`, sau đó `volume = 0.15 × 3`
  (bù mức mất do nén). Giọng phải `asplit=2` — một nhánh làm khoá sidechain, một nhánh vào mix (một nhãn filtergraph chỉ dùng được 1 lần,
  ffmpeg bản Linux báo lỗi nếu dùng lại). Duck sâu **6–12 dB** khi có lời.
- **Vì sao:** nhạc tự hạ khi có lời, tự lên khi nghỉ; release 500 ms giữ nhạc còn hạ ~100 ms sau chữ cuối (test chứng minh), không bật lên ngay giữa câu.
- **Nguồn:** `tools/audio/audio_mixer.py` (`_duck`, `_full_mix`), `tests/tools/test_audio_mixer_ducking_timing.py`.
- **So với luật đang có:** `e365.final_mix` (edit-auto365, không sửa) dùng `threshold=0.03:ratio=6:attack=15:release=300`.
  Attack 200 ms của OpenMontage **chậm** — chữ đầu câu nghe lẫn nhạc to; release 300 ms của e365 dễ "bơm" giữa các chữ.
  → Em làm `scripts/tron_nhac.py` (mục C) sửa cả hai: nhìn trước 0,12 s + giữ duck qua khoảng nghỉ < 1,2 s. Bản dựng e365 vẫn giữ nguyên.

### A3. Khoét nhạc dải 2–4 kHz
- **Kỹ thuật:** EQ trên NHẠC (không phải giọng): cắt **-2…-4 dB quanh 3 kHz**, Q rộng.
- **Vì sao:** 2–4 kHz là "dải nghe rõ chữ"; nhạc chiếm dải này thì giọng chìm trên loa điện thoại dù mức tổng đúng.
- **Nguồn:** `skills/creative/sound-design.md` (Ducking rules, AI-specific tips), `skills/creative/music-gen-usage.md` (Applying, mục 7).
- **So với luật đang có:** skill mới chỉ THÊM rõ 3,2 kHz cho giọng; khoét nhạc là bổ sung (đã đưa vào `tron_nhac.py`, mặc định -3 dB, `--khoet 0` để tắt).

### A4. Chọn nhạc nền đặt dưới lời MC
- **Kỹ thuật:** chỉ nhạc **không lời** dưới giọng; chọn bài **đều năng lượng** (tránh crescendo/drop đột ngột ngay chỗ MC nói); tránh bài có
  hi-hat sáng/dày (chiếm 2–4 kHz). Một clip một bài, chỉ đổi khi có bước ngoặt nội dung rõ.
  BPM tham chiếu: demo sản phẩm năng lượng cao **120–140**, quảng bá vui **110–130**, giải thích chuẩn 90–110, chậm/tin cậy 60–80.
- **Vì sao:** lời bài hát cạnh tranh với lời MC; drop to ngay câu chốt làm mất chữ.
- **Nguồn:** `skills/creative/sound-design.md` (Music Selection), `skills/creative/music-gen-usage.md` (BPM, Key Prompting Rules).
- **So với luật đang có:** anh đã chốt nhạc trap/phonk/sport có cao trào cho clip ô tô (VF3 "Need for Speed", Ford "Gear" 129 BPM — nằm đúng dải 120–140)
  và clip **highlight chỉ nhạc** có cấu trúc mở–cao trào–drop. Luật anh THẮNG. Luật OpenMontage chỉ dùng như mẹo: **đặt drop/cao trào vào đoạn MC nghỉ hoặc
  đoạn hình không lời**, không đè lên câu chốt.

### A5. Chọn đoạn nhạc theo năng lượng (bỏ intro lặng)
- **Kỹ thuật:** đo `ebur128` (độ to momentary mỗi 100 ms) → trung bình theo giây; giây "sống" khi > **-40 LUFS** (-50 cho nhạc rất êm, -30 cho nhạc mạnh);
  lấy điểm bắt đầu = giây sống đầu tiên, hoặc cửa sổ dài bằng clip có độ to trung bình cao nhất; nhạc còn lại từ điểm đó ngắn hơn clip → nối vòng.
- **Vì sao:** nhiều bài Mixkit có intro 5–15 s gần im — clip 30–60 s mở bằng intro lặng thì mất năng lượng hook.
- **Nguồn:** `tools/analysis/audio_energy.py`, `tests/tools/test_audio_energy_windows.py`.
- **So với luật đang có:** chưa có. `tron_nhac.py` dùng biến thể: cửa sổ có (trung bình − 0,5 × độ lệch) cao nhất — vừa đủ năng lượng vừa **đều** (hợp A4).

### A6. Nối vòng nhạc / hoà âm chỗ nối
- **Kỹ thuật:** bài ngắn hơn clip → lặp, hoà âm (crossfade) **2–3 s** ở chỗ nối; tốt nhất là chọn bài đủ dài để khỏi lặp.
  Nhạc nhiều đoạn (mở/thân/chốt/kết) thì nối các đoạn bằng crossfade trong bộ trộn.
- **Nguồn:** `skills/creative/music-gen-usage.md` (Looping, Section-Mapped).
- **So với luật đang có:** `e365.music_bed` hoà âm 1,5 s → giữ 1,5 s (đã chạy ổn trên nhiều clip). `tron_nhac.py` cũng dùng 1,5 s.

### A7. Nhạc theo đoạn (chỉ chạy ở một số khúc)
- **Kỹ thuật:** nhạc chỉ phát ở các khúc chỉ định (vd. đoạn MC mở/kết), tắt hẳn ở khúc khác (vd. đoạn tiếng hiện trường/thi công);
  mỗi khúc fade vào/ra **0,5 s**, nhưng fade **không quá nửa độ dài khúc** (khúc ngắn mà fade dài → fade vào chưa xong đã phải ra, nhạc lọt ra ngoài khúc).
- **Nguồn:** `tools/audio/audio_mixer.py` (`_segmented_music`), `tests/tools/test_segmented_music_short_fades.py`.
- **So với luật đang có:** chưa có; dùng khi anh muốn đoạn tiếng thật (máy, thợ nói) không có nhạc.

---

## B. Lỗi kỹ thuật khi trộn bằng ffmpeg (bài học từ test OpenMontage)

### B1. `amix` luôn để `normalize=0`
- **Lỗi:** `amix` mặc định chia mỗi đầu vào cho số đầu vào → 2 lớp: giọng tụt **-6 dB**; 6 đoạn lời ghép: tụt **-15,6 dB** (20·log10 N) → nhạc đè giọng.
- **Cách làm:** mọi `amix` dùng `normalize=0`, cuối chuỗi luôn có `loudnorm` (có hạn đỉnh) hoặc `alimiter=limit=1:level=0` để tổng không kịch khi ghi PCM số nguyên.
- **Nguồn:** `tools/audio/audio_mixer.py` (`_limiter_filter`), `tests/tools/test_audio_mixer_amix_normalize.py`.
- **So với luật đang có:** `e365.final_mix` đã dùng `normalize=0` + loudnorm → đúng. Ghi để mọi lệnh ffmpeg tự viết sau này nhớ.

### B2. Fade nguồn TRƯỚC rồi mới dời mốc (`adelay`)
- **Lỗi:** `afade=t=out` mặc định `st=0`; đặt sau `adelay` thì nó fade khoảng lặng đã chèn → track bị dời mốc im luôn.
- **Cách làm:** thứ tự `volume → afade in → afade out (st = độ dài nguồn − fade) → adelay`. Độ dài nguồn đo bằng ffprobe; không đo được thì báo lỗi rõ tên file.
- **Nguồn:** `tools/audio/audio_mixer.py` (`_track_filters`), `tests/tools/test_audio_mixer_track_fades.py`.

### B3. Độ dài bản mix = độ dài hình
- **Kỹ thuật:** sau duck, đuôi nhạc có thể mất khi giọng hết → `apad=whole_dur=<giây>,atrim=duration=<giây>` theo đúng độ dài video, cả cho khoá sidechain.
- **Nguồn:** `tools/audio/audio_mixer.py` (`target_duration`), `tests/tools/test_audio_mixer_target_duration.py`.
- **So với luật đang có:** `e365.mux` đã đệm lặng + cắt theo độ dài hình (không `-shortest`) → trùng ý, giữ.

### B4. `loudnorm` nâng tần số lấy mẫu lên 192 kHz
- **Kỹ thuật:** sau `loudnorm` luôn `aresample=48000` (hoặc `-ar 48000`), không thì file ra 192 kHz nặng gấp 4.
- **Nguồn:** `tools/audio/audio_mixer.py` (`_loudnorm_filter`).
- **So với luật đang có:** `e365.final_mix` đã có `-ar 48000` → đúng.

### B5. Tách tiếng không ép 16 kHz mono
- **Kỹ thuật:** khi tách tiếng từ video để dựng, giữ tần số và số kênh gốc; chỉ hạ 16 kHz mono cho bản đưa vào nhận giọng (Whisper).
- **Nguồn:** `tests/tools/test_audio_mixer_extract_fidelity.py`.
- **So với luật đang có:** `giong_mc.py` đọc 48 kHz → đúng.

---

## C. Công cụ mới: `scripts/tron_nhac.py` (duck có nhìn trước + chuẩn -14 LUFS)
Gom A1–A6 + B1–B4 thành 1 lệnh, numpy/scipy/ffmpeg, không import OpenMontage, không gọi mạng.
- Mức nhạc đặt theo **LU đo được** (BS.1770, cổng -70/-10): khi nói = giọng − `--duoi` (20), nghỉ dài/không lời = giọng − `--nghi` (10).
- Vùng nói: RMS 20 ms so nền ồn; khoảng nghỉ < `--giu` 1,2 s vẫn giữ duck (chống bơm); nhạc hạ trước chữ đầu `--truoc` 0,12 s;
  hạ nhanh τ 0,08 s, lên chậm τ 0,6 s; khoét nhạc 3 kHz -3 dB; fade vào 0,3 s / ra 1,5 s (giống e365).
- Tổng → -14 LUFS bằng gain tuyến tính (không loudnorm động → không bơm) → hạn đỉnh thật (lấy mẫu ×4, nhìn trước 5 ms) ≤ -1,5 dBTP.
- Soát độc lập bằng `ffmpeg ebur128=peak=true` + đo lại khoảng cách nhạc dưới giọng → ĐẠT / CẦN NGHE LẠI; `--stem` ra track giọng + nhạc cùng gain cho CapCut.

Đo thật 11/12/2026 (giọng VF3 C9859 đã qua `giong_mc.py`, nhạc Mixkit):
| Thử | LUFS | Đỉnh thật | LRA | Nhạc dưới giọng khi nói | khi nghỉ dài |
|---|---|---|---|---|---|
| C9859 (8,6 s, nói liền) + Gear | -14,0 | -5,2 dBTP | 2,7 | 19,8 LU | — (không có nghỉ dài) |
| C9859 + Deep Urban | -14,0 | -5,0 | 2,7 | 19,8 LU | — |
| C9859 GỐC (chưa lọc, mp4) + Gear | -14,0 | -7,3 | 1,4 | 20,5 LU | — |
| 2 s lặng + C9859 + 3 s nghỉ + C9859 (25 s) + Gear | -14,0 | -2,8 | 11,9 | 19,3 LU | 10,3 LU |
| như trên, ép -9 LUFS (thử limiter) + Turn This Up | -9,3 | -1,6 | 10,4 | 19,4 LU | 10,7 LU (limiter -6 dB) |
Stem nhạc (bản 25 s): ~-32,5 LUFS (3 s) khi MC nói, lên ~-23,5 khi nghỉ — duck rõ, không bơm giữa chữ.

**So với luật đang có:** chưa thay `e365.final_mix` (skill khác, không sửa). Dùng `tron_nhac.py` khi: trộn tay 1 clip MC, làm bản nghe thử nhạc
(vd. anh đổi nhạc → nháp nghe nhanh), hoặc gắn vào build.py của DỰ ÁN thay bước final_mix nếu anh muốn duck không bơm.

---

## D. Độ to theo nền tảng
| Nền tảng | LUFS | Đỉnh thật | Ghi chú |
|---|---|---|---|
| YouTube / Shorts | -14 | -1,5 dBTP | chỉ HẠ bài to hơn, không nâng bài nhỏ → bài -18 phát ra vẫn nhỏ |
| TikTok | -14 | -1 dBTP | ưu tiên 2–4 kHz cho loa điện thoại |
| Instagram Reels | -14 | -1 dBTP | |
| Spotify | -14 | -2 dBTP | |
| Apple Podcasts | -16 | -1 dBTP | |
Nội dung nhiều lời: -16…-14 LUFS, độ động (LRA) **6–12 LU**. Kỹ thuật: 48 kHz, 24-bit, AAC ≥ 192 kbps, nền ồn < -60 dB.
- **Nguồn:** `skills/creative/sound-design.md` (Platform Loudness Targets, Technical specs).
- **So với luật đang có:** skill chốt -14 LUFS / -1,5 dBTP cho mọi bản mix cuối → THẮNG (đáp ứng luôn TikTok/Reels -1). Chỉ khi giao bản Spotify mới cần -2 dBTP.
  e365 xuất AAC 256k → trên mức tối thiểu. LRA 6–12 dùng làm thêm 1 tiêu chí soát bản mix (bản thử 25 s: 11,9 → sát trần vì có 2 s lặng đầu).

---

## E. Xử lý giọng AI (TTS) — cho video giọng đọc AI (vd. skill video-giai-thich)
- **Chuỗi:** highpass **80–100 Hz** (24 dB/oct) → cắt ~500 Hz (hộp) → thêm **2–5 kHz +2…+3 dB** → giảm nhẹ 6–8 kHz (giọng AI hay chói/xì)
  → tuỳ chọn thêm 120–250 Hz cho giọng AI mỏng → nén **3:1**, attack 1–5 ms, release 10–20 ms (bơm thì 30 ms), ngưỡng ≈ -26 dB, giảm 4–6 dB, bù +6 dB
  → de-ess 6–8 kHz → limiter -1,5 dBTP. Giọng AI có thể có vạch lạ 4–6 kHz → notch hẹp nếu thấy trên ảnh phổ.
- **Vì sao:** giọng AI động không đều (câu to câu nhỏ) → nén quan trọng hơn giọng thật; không có ồn nền → **không cần lọc AI DeepFilterNet**.
- **Nguồn:** `skills/creative/sound-design.md` (AI TTS Mixing).
- **So với luật đang có:** `giong_mc.py` làm cho giọng MC THẬT (lọc ồn + EQ thích nghi + nén 4:1 + 2:1) → giữ nguyên. Chuỗi trên chỉ dùng cho giọng AI.

## F. Đạo diễn giọng AI + duyệt mẫu
- **Kế hoạch giọng** trước khi tạo: ý giọng (vd. "người dẫn ấm, dứt khoát"), nhịp (`conversational`…), đường năng lượng (mở vừa – giữa ấm – kết chậm, chắc),
  chính sách ngắt; từng đoạn có: tốc độ, năng lượng, **từ nhấn**, nghỉ trước/sau (giây). Không ghi chung chung "đọc tự nhiên/truyền cảm".
- **Độ dài nghỉ:** 0,3–0,5 s lấy hơi (giữa vế) · 0,5–1 s hết câu · 1–1,5 s chuyển đoạn / trước ý chính · 1,5–2 s kịch tính · > 2 s dùng rất ít.
  Nghỉ trước câu đảo ý, sau con số gây bất ngờ, trước câu chốt. Quá nhiều ngắt → nghe diễn kịch, chậm.
- **Cổng mẫu:** tạo thử **đoạn khó nhất** (không phải đoạn đầu) → nghe giọng/nhịp/ngắt/nhấn → đạt mới tạo cả bài; đổi giọng, tốc độ, model → thử lại mẫu.
  Lưu đường dẫn mẫu đã duyệt + thông số. Giọng offline (không có điều khiển cảm xúc) → dựa vào dấu câu, câu ngắn, tách đoạn.
- **Nguồn:** `skills/meta/voice-performance-director.md`, `.agents/skills/avatar-video/references/scripts.md` (Pause Duration Guide),
  `skills/pipelines/localization-dub/asset-director.md` (duyệt 1 mẫu cảnh quan trọng nhất trước).
- **So với luật đang có:** chưa có trong am-thanh-mc; áp cho clip giọng AI miễn phí (video-giai-thich). Clip MC thật không áp.

## G. Phụ đề khớp giọng
- **Kỹ thuật:** nhận giọng có mốc từng từ (Whisper + VAD bỏ đoạn lặng); bản cuối dùng model `large-v3`; 1 người nói → không cần tách người nói.
  Cue bắt đầu đúng lúc **bắt đầu chữ** (không sớm hơn), kết thúc **+200 ms** sau chữ cuối, không lấn sang câu sau / người sau.
  Dọc 9:16: **3–4 từ/cue, ≤ 20 ký tự/dòng**; ngang 16:9: 6–8 từ, ≤ 42 ký tự. Người xem đọc ~15 ký tự/s; mỗi cue 0,5–5 s.
  Phụ đề ở 20 % dưới khung, không che mặt. Soát: nghe lại 3–5 đoạn bất kỳ xem mốc có khớp miệng.
- **Lỗi kỹ thuật:** mốc SRT làm tròn mili-giây phải nhớ sang giây (0,9999 s → `00:00:01,000`, không ra `00:00:00,1000`).
- **Nguồn:** `skills/core/whisperx.md`, `skills/core/subtitle-sync.md`, `tests/tools/test_subtitle_timestamps.py`.
- **So với luật đang có:** chữ pop-up của anh (1–3 dòng, 3–5 chữ/dòng, cụm đủ nghĩa, logo 3M), chữ kênh GLV, vùng an toàn TikTok → THẮNG.
  Mục này chỉ dùng cho **phụ đề chạy theo lời** và để soát mốc giọng: +200 ms đuôi cue và "không sớm hơn chữ" là bổ sung.

## H. SFX — thời điểm
- Whoosh **400–500 ms**, bắt đầu **10–20 ms trước** chuyển cảnh, đỉnh năng lượng trùng lúc hình đổi mạnh nhất; chỉnh lệch theo từng khung.
  Pop/pluck chữ hiện < 200 ms (-15…-12 dB) · click < 100 ms (-20…-15) · riser 1–3 s dẫn tới câu chốt · impact < 300 ms (-12…-6) cho số liệu chốt.
  Chồng nhiều whoosh → mỗi cái một dải tần khác nhau. SFX đè lên lời MC → âm lượng ≤ 0,2–0,3 (không 0,5+).
- **Nguồn:** `skills/creative/sound-design.md` (SFX Placement), `.agents/skills/website-to-video/references/step-3-storyboard.md`.
- **So với luật đang có:** `e365.sfx_place(align="peak")` + bảng gain `assets/sfx/QUY_TAC_SU_DUNG.md` của edit-auto365 → THẮNG. Mẹo "sớm 10–20 ms" và
  "SFX đè lời ≤ 0,3" là bổ sung khi tự đặt SFX.

## I. Nguồn âm thanh là sản phẩm (podcast / lồng tiếng)
- Không mã hoá lại tiếng nguồn ở chất lượng thấp hơn; mọi clip cắt từ cùng một nguồn phải **cùng độ to** (soát đều mức giữa các bản giao).
- Nguồn yếu → làm sạch giọng **trước** khi nhận giọng/phụ đề (nhận chữ chính xác hơn).
- Lồng tiếng sang ngôn ngữ khác: câu dịch dài hơn 20–30 % → không vừa mốc gốc; soát lệch độ dài tiếng lồng so với hình.
- Kết thúc clip trích lời: đừng cắt ngay khi tiếng hết — để chữ đủ thời gian đọc.
- **Nguồn:** `skills/pipelines/podcast-repurpose/` (executive-producer, script-director, edit-director, compose-director),
  `skills/pipelines/localization-dub/` (executive-producer, compose-director).
- **So với luật đang có:** khớp quy trình hiện có (giong_mc trước khi dựng). Bổ sung: soát cùng độ to giữa nhiều clip cắt từ 1 buổi quay.

## J. Kiểm tra cuối
- Nghe thử bản mix trên **loa điện thoại**: giọng chìm → khoét nhạc 2–4 kHz sâu hơn hoặc duck sâu hơn (`--duoi 22`), không tăng tổng.
- Dùng `ebur128` (momentary 100 ms) để vẽ/đọc đường độ to khi cần soát chỗ nhạc to lên bất thường.
- **Nguồn:** `skills/creative/sound-design.md` (Applying, mục 8), `tools/analysis/audio_energy.py`.

---
**Không có trong OpenMontage** (đã tìm, không thấy kỹ thuật cụ thể): room tone, J-cut/L-cut âm thanh, khử vang. Giữ theo `quy-trinh-am-thanh.md`
(ghi 3–5 s phòng im khi quay; vang → mic gần) — chưa thêm luật mới cho các mục này.
