# Học từ thư viện OpenMontage (11/12/2026)

Tài liệu tham khảo cho skill `openmontage-video` và `rough-cut`. Mỗi mục gồm: **kỹ thuật** · **vì sao** · **thông số / lệnh** · **nguồn** (đường dẫn trong `OpenMontage/skills/`).
Chỉ BỔ SUNG kỹ năng, không thay luật cũ. Mọi lệnh FFmpeg dưới đây đã chạy thử với FFmpeg 9 trên máy (bản gyan.dev full build).

## 0. Thứ tự ưu tiên luật

1. Lời anh trong buổi làm việc và sổ giao thức anh – em.
2. Luật đã có của xưởng (skill `openmontage-video`, `rough-cut`, `am-thanh-mc`, `video-giai-thich`, bộ máy highlight Prado v10, luật chữ/màu từng kênh).
3. Tài liệu này (học từ OpenMontage).

Khi OpenMontage nói khác luật xưởng → **luật xưởng thắng**, chỗ vênh ghi ở mục 14.

**Gu chủ (bất biến, áp cho mọi mục bên dưới):** không mũi tên, không tracking 3D, không glow/flare, không grain cho highlight; minh hoạ phải khớp lời MC và là **hình thật đúng xe, đúng mã phim**; thiếu hình đúng thì báo và để trống; mỗi clip: **nháp → anh duyệt → mới đưa vào CapCut**; sửa project CapCut chỉ đúng phần anh nói.

---

## 1. Kiểm kê nguồn có số đo (source media review)

**Kỹ thuật.** Trước khi lập kế hoạch, mở thật từng file: probe kỹ thuật, ảnh tóm tắt (contact sheet), cảnh cắt, độ sáng/độ nét. Ghi bảng log: file · máy quay (Sony / Pocket / iPhone) · vai trò (MC, thi công, thành phẩm, insert sản phẩm, ngoài đường) · đoạn dùng được · rủi ro (VFR, tối, rung, lộ biển số).
**Vì sao.** OpenMontage coi việc lập kế hoạch khi chưa xem nguồn là lỗi chặn: không được suy nội dung từ tên file; kế hoạch phải phản ánh rủi ro chất lượng của nguồn.
**Thông số / lệnh.**
```powershell
# Thông số luồng hình: codec, khung, fps danh định và fps trung bình (khác nhau = VFR)
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate:stream_side_data=rotation -of csv=p=0 "in.mp4"
# Ảnh tóm tắt 1 khung/giây, 8 ô — xem nhanh nội dung cả clip
ffmpeg -y -i "in.mp4" -vf "fps=1,scale=270:-1,tile=4x2" -frames:v 1 "sheet.png"
# Clip dài: 1 khung mỗi 5 s
ffmpeg -y -i "in.mp4" -vf "fps=1/5,scale=320:-1,tile=6x4" -frames:v 1 "sheet_dai.png"
# Độ sáng trung bình từng khung (YAVG 50–200 là ổn; <50 tối, >200 cháy)
ffmpeg -i "in.mp4" -vf "signalstats,metadata=mode=print:key=lavfi.signalstats.YAVG:file=yavg.txt" -an -f null -
# Độ nhoè (blurdetect: số càng cao càng nhoè) — so giữa các take để chọn take nét
ffmpeg -i "in.mp4" -vf "blurdetect=block_width=32:block_height=32,metadata=mode=print:key=lavfi.blur:file=blur.txt" -an -f null -
# VFR (điện thoại, Pocket) → CFR trước khi ghép, tránh lệch tiếng
ffmpeg -i "vfr.mp4" -fps_mode cfr -r 30 -c:v libx264 -crf 18 -c:a aac "cfr.mp4"
```
**Nguồn.** `meta/reviewer.md` (Source Understanding Review), `creative/video-understand-usage.md` (ngưỡng blur/độ sáng/độ tương phản), `creative/video-stitching.md` (VFR), `pipelines/talking-head/scene-director.md` (Step 0 Footage Analysis).

## 2. Dò điểm cắt cảnh tự động (scene detection)

**Kỹ thuật.** Dò cảnh cắt để chia footage thi công dài thành từng shot, hoặc đếm nhịp cắt của clip mẫu.
**Vì sao.** Biết ranh giới shot giúp chọn đoạn nhanh và đo nhịp dựng; ngưỡng phải chỉnh theo loại nội dung, không đoán.
**Thông số.** MC một máy: ngưỡng thấp, shot tối thiểu 3 s · montage nhanh / highlight: ngưỡng cao, shot tối thiểu 0,5 s · camera lia nhiều: dùng kiểu thích nghi (adaptive) để tránh báo cắt giả. Luôn xem số liệu trước rồi đặt ngưỡng ngay dưới đỉnh thật nhỏ nhất; gộp cảnh ngắn hơn ngưỡng tối thiểu vào cảnh bên cạnh.
```powershell
# Ghi thời điểm cắt cảnh (scdet: threshold 8–12 cho footage thật; tăng nếu báo thừa)
ffmpeg -i "in.mp4" -vf "scdet=threshold=10:sc_pass=1,metadata=mode=print:file=cuts.txt" -an -f null -
# Nếu đã cài PySceneDetect (miễn phí, pip install scenedetect[opencv]):
scenedetect -i "in.mp4" --stats stats.csv detect-content -t 27 -m 1s list-scenes save-images
```
**Nguồn.** `creative/scene-detect-usage.md` (bảng preset theo loại nội dung, quy trình stats CSV).

## 3. Phân tích clip mẫu (reference analysis)

**Kỹ thuật.** Khi anh gửi clip mẫu (TikTok, Reels, YouTube) để học: tải về, cắt cảnh (mục 2), trích khung đại diện, rồi lập báo cáo theo **5 khía cạnh cho từng shot / nhóm shot**:
- **Chủ thể:** xe gì, chi tiết nào, người (MC, thợ), cách chủ thể xuất hiện/biến mất/đổi giữa các shot.
- **Chuyển động chủ thể:** thao tác theo thứ tự (xịt dung dịch → đặt phim → gạt), tương tác tay – bề mặt.
- **Bối cảnh:** lớp chữ/đồ hoạ ghi **riêng** (font, màu, vị trí, cách vào/ra); góc nhìn (flycam, macro, từ trên xuống, cầm tay, chân máy cố định, quay từ trong xe); nơi chốn; giờ; ánh sáng.
- **Khung hình:** cỡ cảnh (cận đặc tả / cận / trung / toàn), vị trí chủ thể, tiền – trung – hậu cảnh, thay đổi trong shot.
- **Máy quay:** tốc độ (thật / slow-mo / tua nhanh / speed ramp), ống kính, độ cao, góc, lấy nét, độ rung, kiểu di chuyển.

Ghi rõ **"không có"** cho khía cạnh không áp dụng — bỏ trống là lỗi hay gặp nhất. Kèm: số shot, thời lượng trung bình mỗi shot (ASL), số cắt/phút, phần trăm shot chuyển động thật so với ảnh tĩnh zoom, bảng màu chủ đạo, kiểu chữ, kiểu chuyển cảnh, cấu trúc nhạc (mở – cao trào – đỉnh – hạ – kết), và **2–3 điều làm clip hiệu quả** (kỹ thuật hook, nhịp, chuyển cảnh, giọng).
**Vì sao.** Phân tích có cấu trúc thì bước sau nhấc thẳng thông số ra dựng; mô tả cảm tính ("sang", "cinematic") không ra được pixel.
**Luật kèm theo.** Mẫu là **cảm hứng, không sao chép**: mỗi bản của xưởng phải có ít nhất một điểm khác (xe khác, góc kể khác, cách minh hoạ khác). Không đoán clip dùng video thật hay ảnh tĩnh zoom — đo bằng mắt từng shot. Nếu học kiểu mới: làm **mẫu 10–15 s** (hook + 1 đoạn giữa) cho anh xem trước khi dựng cả clip.
**Lệnh đo nhịp.**
```powershell
ffmpeg -i "mau.mp4" -vf "scdet=threshold=10:sc_pass=1,metadata=mode=print:file=cuts.txt" -an -f null -
# Đếm số cắt: (Select-String -Path cuts.txt -Pattern pts_time).Count ; ASL = thời lượng / (số cắt + 1)
ffmpeg -i "mau.mp4" -vf "select='gt(scene,0.3)',scale=360:-1,tile=5x4" -frames:v 1 "mau_keyframes.png"
```
**Nguồn.** `meta/video-reference-analyst.md` (5 khía cạnh, phân loại chuyển động, khác biệt hoá, mẫu trước), `creative/cinematic.md` (thay tính từ cảm xúc bằng thông số), `meta/reviewer.md` (Reference Alignment Review).

## 4. Kế hoạch B-roll / minh hoạ theo từng câu lời MC

**Kỹ thuật.** Đi từng câu kịch bản/lời MC và lập bảng **"lời → hình"**:

| Mốc | Câu MC | Cần hình gì | Nguồn (ưu tiên) | Góc nhìn | Dài | Dự phòng |
|---|---|---|---|---|---|---|
| 0:12–0:16 | "dán toàn bộ kính lái…" | thợ gạt kính lái VF3 | footage Sony thi công | cận tay + kính | 3–4 s | để trống + báo |

Mỗi câu hỏi 5 điều: MC đang nói gì · kịch bản có ghi gợi ý hình không · có vật cụ thể (kính, đèn, mã phim) → hình thật · có khái niệm trừu tượng (cản nhiệt, UV) → đồ hoạ trên hình thật · đoạn dài bao nhiêu.
**Chấm điểm từng hình 1–5:** 5 dùng ngay · 4 cắt/trim nhẹ · 3 dùng được nếu chỉnh màu · ≤2 tìm lại. Chỉ dùng từ 3 trở lên. **Sai góc nhìn tốn công sửa hơn sai màu** — sai góc thì tìm shot khác, không cố crop.
**Mật độ:** clip ngắn <60 s: lớp minh hoạ/chữ mỗi 3–5 s; MC đứng một mình quá ~30 s liền thì chèn B-roll hoặc lớp minh hoạ. Clip MC 1–10 phút: 3–6 lớp đồ hoạ/phút, mỗi lớp 3–5 s, **hiện đúng lúc MC nói từ đó**, đổi kiểu (không 5 thẻ chữ liên tiếp). B-roll chiếm 35–50 % thời lượng clip giảng giải; mỗi đoạn B-roll 5–8 s ở clip dài, 1–3 s ở clip ngắn.
**Vì sao.** Hình khớp lời là luật số một của xưởng; bảng này buộc kiểm từng câu thay vì rải hình theo cảm giác.
**Thứ tự nguồn của xưởng (thắng OpenMontage):** footage dự án trên NAS → video/ảnh thật đúng xe từ hãng, kênh AES/3M, YouTube, mạng xã hội → (chỉ khi anh cho phép) đồ hoạ/AI. Không tự động chuyển sang ảnh AI khi thiếu — **để trống và báo anh**. Một source không dùng quá 2–3 lần trong một clip.
**Nguồn.** `creative/broll-planning.md` (B-roll brief, chấm điểm, POV), `creative/enhancement-strategy.md` (mật độ overlay), `pipelines/talking-head/scene-director.md` (Step 1–2: hiểu nội dung, đặt overlay đúng lời), `creative/long-form.md` (tỉ lệ B-roll).

## 5. Cắt lời MC: bỏ gì, giữ gì

**Kỹ thuật.**
- **Bỏ:** tiếng ừm/à, câu nói vấp làm lại (giữ lần đọc cuối/tốt nhất), lặng >1,5 s rút còn ~0,5 s, ý lạc đề, ý lặp.
- **Giữ:** nghỉ lấy hơi 0,3–0,8 s giữa câu, nghỉ nhấn mạnh có chủ ý, từ nối ("Rồi…", "Và…") giúp mạch lời trôi.
- Cắt **đúng ranh giới từ**, chừa đệm 0,08 s hai đầu để không cụt âm. Clip ngắn cắt gắt; clip dài để thở.
- Sau khi nhận giọng (ASR), soát các từ độ tin cậy <0,7 — tên riêng, tên hãng hay sai ("3M", "Crystalline", "CR BLK", "Titan Black", tên xe) — rồi lập **từ điển sửa** dùng chung cho phụ đề và chữ.
- Bước nhảy hình do cắt lời (jump cut) trên cùng một góc máy: che bằng zoom nhẹ 1,02–1,05× hoặc chèn B-roll đè lên chỗ nối.
**Lệnh.**
```powershell
# Liệt kê khoảng lặng (khớp rough_cut.py analyze --noise-db -35 --min-silence 0.45)
ffmpeg -i "mc.mp4" -af silencedetect=noise=-35dB:d=0.5 -f null - 2>&1 | Select-String "silence_(start|end)"
```
**Vì sao.** Cắt cụt giữa từ hoặc xoá hết khoảng thở làm giọng MC nghe như máy; giữ đúng các nhịp tự nhiên mà vẫn gọn.
**Nguồn.** `creative/video-editing.md`, `pipelines/talking-head/edit-director.md` (padding 0,08 s), `pipelines/talking-head/compose-director.md` (soát ASR, từ điển sửa), `creative/screen-recording.md` (zoom 1,02× che jump cut).

## 6. J-cut, L-cut và chọn chuyển cảnh

**Kỹ thuật – chọn chuyển cảnh theo quan hệ hai shot:**

| Quan hệ shot N → N+1 | Chuyển cảnh |
|---|---|
| Cùng cảnh, hành động liên tục | Cắt thẳng (hard cut) |
| Cùng chủ đề, khác góc/take | Cắt thẳng + J/L-cut tiếng |
| Đổi chủ đề / đoạn mới | Hoà hình (dissolve) 0,3–0,5 s (clip ngắn) · 0,5–1 s (clip dài) |
| Thời gian trôi / đổi không khí | Hoà hình 1–1,5 s |
| Ngắt lớn (mở → thân → kết) | Mờ qua đen 0,3–1 s |
| Chuyển giữa người nói / từ MC sang cảnh thi công | J-cut hoặc L-cut 0,3–0,5 s |

- **L-cut:** tiếng shot trước kéo dài sang hình shot sau (MC nói nốt câu khi hình đã sang cảnh thi công). **J-cut:** tiếng shot sau vào trước hình (tiếng máy khò, tiếng gạt vào trước khi hình cắt sang). Dùng ở 3–4 điểm nối khó nhất — ghép hai shot chặt hơn mọi hiệu ứng hình.
- **Kiềm chế:** cả clip chỉ dùng tối đa ~4 kiểu chuyển cảnh; phần lớn là cắt thẳng; không 3 kiểu khác nhau trong 15 s đầu. Tránh wipe, trượt đẩy, zoom blur, tách RGB, light leak, glitch — nếu clip chán thì sửa chọn shot và nhịp, đừng thêm hiệu ứng.
- Mọi điểm nối tiếng: fade 5–10 ms để không "bụp"; nhạc không bao giờ bị cắt cụt ở điểm nối — crossfade hoặc nén dưới giọng.
**Lệnh.**
```powershell
# L-cut 0,4 s: hình A 2–6 s nối hình B 10–14 s; tiếng A kéo tới 6,4 s, tiếng B bắt đầu từ 10,4 s (tổng vẫn 8 s)
ffmpeg -y -i A.mp4 -i B.mp4 -filter_complex "[0:v]trim=2:6,setpts=PTS-STARTPTS[v0];[1:v]trim=10:14,setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1:a=0[v];[0:a]atrim=2:6.4,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=4.39:d=0.01[a0];[1:a]atrim=10.4:14,asetpts=PTS-STARTPTS,afade=t=in:d=0.01[a1];[a0][a1]concat=n=2:v=0:a=1[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac lcut.mp4
# J-cut: đảo lại — tiếng A dừng sớm (atrim=2:5.6), tiếng B lấy sớm hơn (atrim=9.6:14)
# Hoà hình / mờ qua đen 0,4 s: offset = thời lượng A − 0,4
ffmpeg -y -i A.mp4 -i B.mp4 -filter_complex "[0:v][1:v]xfade=transition=fade:duration=0.4:offset=7.6,format=yuv420p[v];[0:a][1:a]acrossfade=d=0.4[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac xfade.mp4
# transition=fadeblack cho mờ qua đen
```
**Vì sao.** Tiếng dẫn trước/kéo sau làm chỗ cắt "vô hình"; ít kiểu chuyển cảnh thì clip trông có chủ đích.
**Nguồn.** `creative/video-editing.md`, `creative/video-stitching.md` (cây quyết định, thời lượng theo nhịp, xử lý tiếng ở điểm nối), `pipelines/documentary-montage/edit-director.md` (bước 5 vốn từ chuyển cảnh, bước 8 L-cut).

## 7. Nhịp dựng, cắt trên beat, speed ramp

**Kỹ thuật.**
- **Độ dài shot trung bình (ASL):** hành động 2–4 s (15–30 cắt/phút) · quảng cáo/cinematic 4–8 s · tài liệu 6–12 s · montage nhanh 1–3 s (20–40 cắt/phút). Clip dọc ngắn: hình đổi mỗi 1–3 s, không giữ tĩnh quá 3 s; clip dài: có thay đổi hình/tiếng mỗi 3–5 s, không quá 15 s không đổi.
- **Nhịp thở:** thay đổi độ dài shot có chủ đích (dài → vừa → ngắn → ngắn → DÀI → vừa); **không 3 shot cùng độ dài liên tiếp**.
- **Ưu tiên khi cắt (Murch):** cảm xúc → câu chuyện → nhịp → hướng mắt → mặt phẳng 2D → không gian 3D.
- **Cắt trên beat:** cắt quan trọng (reveal, đổi cảnh thành phẩm) rơi đúng phách mạnh; không có dữ liệu beat thì đo BPM rồi cắt theo bội số phách (120 BPM → mỗi phách 0,5 s, mỗi ô nhịp 2 s). Âm nhạc là **lưới thời gian để cắt theo**, không phải lớp rắc thêm lúc cuối.
- **Một khoảng lặng:** ngắt nhạc ~2 s (clip cinematic 3–5 s) ngay trước khoảnh khắc đẹp nhất/câu chốt — dùng một lần, dứt khoát. Nhạc fade ra 3–5 s cuối để khung cuối thở.
- **Cắt từng shot:** tìm khoảnh khắc 2–3 s đắt nhất trong clip 12 s; cắt **trước khi hành động kết thúc hẳn**; chừa 4–6 khung đệm hai đầu cho fade; không đứng hình (freeze) ở cuối — trông như lỗi; shot hero (thành phẩm đẹp nhất) được giữ lâu nhất.
- **Đa dạng cạnh nhau:** hai shot liền nhau không trùng cả chủ thể lẫn cỡ cảnh; không 2 cú lia cùng hướng liền nhau; đổi bảng màu ít nhất mỗi 4 shot.
- **Speed ramp:** đoạn dẫn 1,2–1,5× (thao tác lặp: 2–3×), đoạn kết quả 1,0×; **không giấu thao tác chính sau speed ramp** — tay, điểm tiếp xúc và kết quả phải đọc được.
**Đo beat (tuỳ chọn, miễn phí, cần `pip install librosa`):**
```python
import librosa, json
y, sr = librosa.load("nhac.wav")
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
onset = librosa.onset.onset_strength(y=y, sr=sr)
print(tempo, json.dumps([round(t, 3) for t in librosa.frames_to_time(beats, sr=sr)]))
```
**Vì sao.** Nhịp đều tăm tắp = slideshow; cắt khớp nhạc và có một chỗ lặng tạo cảm xúc mà không cần hiệu ứng.
**Luật xưởng thắng:** clip highlight PPF vẫn theo bộ máy Prado v10 (9:16, ~32 s, 50 fps, chỉ nhạc, ~15 s thi công + ~15 s thành phẩm, drop vào cảnh đẹp nhất); nhạc mỗi clip một bài mới, mood sang trọng/thể thao/khoẻ.
**Nguồn.** `creative/cinematic.md` (ASL, nhịp thở, Murch, lặng nhạc), `creative/short-form.md` (nhịp, speed ramp), `creative/long-form.md` (luật "phải có gì đó xảy ra"), `pipelines/documentary-montage/edit-director.md` (bước 1–4, 7), `creative/screen-recording.md` (tốc độ theo loại thao tác).

## 8. Chỉnh màu và khớp màu giữa các máy

**Kỹ thuật.**
- **Một tông màu cho cả clip** — đổi LUT/tông giữa các cảnh làm clip rời rạc. Footage nhiều máy (Sony thi công, Pocket thành phẩm, iPhone ngoài đường) phải **khớp trước** (cân trắng, phơi sáng) rồi mới phủ tông chung.
- **Thứ tự bộ lọc:** normalize (nếu nguồn log/phẳng) → colortemperature (cân trắng) → colorbalance (bóng/trung/sáng) → curves → eq → lut3d (cuối cùng, 60–80 %).
- Mỗi lần chỉnh ±0,05; **thử trên 1 khung trước** rồi mới render cả clip; cường độ khởi đầu 0,8 chứ không 1,0.
- Có người (MC, khách): bão hoà ≤1,2; soát da không cam/xanh/tím. Bóng hơi nâng (không đen tuyệt đối), vùng sáng hơi cuộn (không trắng cháy).
- **Màu xe, màu phim, logo là bất biến** — tông màu không được làm sai màu sơn/độ tối phim; giữ một khung trung tính để so.
- Chữ/phụ đề sau khi chỉnh màu vẫn phải đạt tương phản ≥4,5:1 với nền.
**Lệnh.**
```powershell
# So độ sáng/màu trung bình giữa 2 máy để khớp (so YAVG, UAVG, VAVG; chênh nhiều → chỉnh colortemperature/eq)
ffmpeg -ss 5 -i "sony.mp4" -frames:v 1 -vf "signalstats,metadata=mode=print:file=sony_stats.txt" -f null -
ffmpeg -ss 5 -i "pocket.mp4" -frames:v 1 -vf "signalstats,metadata=mode=print:file=pocket_stats.txt" -f null -
# Thử tông trên 1 khung, đặt cạnh bản gốc để so
ffmpeg -y -ss 5 -i "in.mp4" -frames:v 1 -filter_complex "[0:v]split[a][b];[b]colortemperature=temperature=6200,colorbalance=rs=-0.03:bs=0.04:rh=0.03:bh=-0.02,eq=contrast=1.06:saturation=1.05[g];[a][g]hstack" "so_mau.png"
# LUT ở 70 % (trộn với bản gốc)
ffmpeg -i "in.mp4" -vf "split[a][b];[b]lut3d='tong.cube'[g];[a][g]blend=all_mode=normal:all_opacity=0.7,format=yuv420p" -c:v libx264 -crf 18 -c:a copy "out.mp4"
```
Công thức khởi đầu: **ấm** `colorbalance=rs=0.06:gs=0.02:bs=-0.04:rh=0.05:gh=0.01:bh=-0.03,eq=contrast=1.05:saturation=1.08:brightness=0.01` · **lạnh/kỹ thuật** `colorbalance=rs=-0.03:gs=-0.01:bs=0.06:rh=-0.02:gh=0.01:bh=0.04,eq=contrast=1.06:saturation=0.95` · **năng lượng** `curves=all='0/0 0.15/0.08 0.5/0.52 0.85/0.92 1/1',eq=contrast=1.15:saturation=1.2` (không dùng cho cảnh có MC vì bão hoà 1,2).
**Vì sao.** Nhảy màu ở điểm nối lộ ngay là ghép nhiều máy; tông nhẹ đọc tốt hơn trên điện thoại.
**Luật xưởng thắng:** không grain (OpenMontage gợi ý "film grain" cho cinematic — bỏ); không glow/flare; tông "cinematic" của highlight theo bộ máy đã duyệt.
**Nguồn.** `core/color-grading.md`, `creative/cinematic.md` (luật chỉnh màu), `creative/commercial-product-video.md` (màu sản phẩm là bất biến), `core/ffmpeg.md`.

## 9. Cấu trúc video quảng cáo sản phẩm (xe, phim, đèn, phụ kiện)

**Kỹ thuật.**
- **Tách bất biến và biến số sáng tạo.** Bất biến: đúng đời xe, màu sơn, mâm, cụm đèn, mã phim/mã sản phẩm, logo, layout tem. Biến số: bối cảnh, ánh sáng, đường máy, nhạc. Một shot đẹp nhưng sai xe/sai sản phẩm = **không dùng được** (lỗi chặn, điểm phong cách cao không bù được).
- **Viết ý tưởng shot như một sự kiện nhìn thấy được**, không dùng tính từ: "vệt sáng chạy dọc nắp capo PPF bóng trong khi nền tối đứng yên", thay vì "sang trọng, cinematic".
- **Vai trò shot** (chọn vai trò cần, không bắt buộc đủ 5):
  1. *Hero ¾* — lộ dáng xe; đường máy chậm hoặc máy đứng + ánh sáng chạy; không góc rộng méo xe.
  2. *Chi tiết / insert* — chất liệu (độ bóng PPF, mép phim, bi đèn); cận, lấy nét đúng chỗ.
  3. *Thao tác* — tay + điểm tiếp xúc + kết quả trong **cùng khung**, đủ ổn định để đọc thao tác (xịt, đặt phim, gạt, cắt mép, lắp bi).
  4. *Khoảnh khắc biểu cảm* — một chuyển động mạch lạc phục vụ ý tưởng (đèn bật sáng, nước trượt trên PPF).
  5. *Packshot / khung kết* — sản phẩm và chữ đọc được ở kích thước giao, giữ đủ lâu để đọc (≥2–3 s), chữ đặt riêng, không vẽ chữ lên bề mặt chuyển động.
- **Insert sản phẩm** ưu tiên cảnh thấy trọn sản phẩm, đủ sáng, rõ logo (trùng luật Vios 10/12).
- **Âm thanh củng cố sự kiện vật lý** (tiếng gạt khi thấy gạt, tiếng bật đèn khi đèn sáng); không thêm tiếng gợi một cơ chế sản phẩm không có.
- **Khung cấu trúc clip dọc ngắn:**
  - 15 s: hook 0–1 s · bối cảnh 1–3 s · nội dung 3–12 s · kết quả/CTA 12–15 s.
  - 30 s: hook 0–1 s · vấn đề 1–5 s · giải pháp (đổi hình mỗi 2–3 s) 5–22 s · kết quả 22–28 s · CTA 28–30 s.
  - 60 s: kết quả trước 0–2 s · "làm thế nào" 2–8 s · 3–5 bước ~8 s/bước 8–45 s · trước/sau 45–55 s · CTA + nối vòng về đầu 55–60 s.
- **Luật hook:** khung 1 phải có chuyển động và có điểm nhìn (không logo, không màn đen, không "xin chào"); chữ hook hiện trong 0,5 s đầu; giọng/nhạc vào ngay. Mục tiêu giữ chân: ≥70 % ở giây thứ 3.
- **Thang chấm bản dựng (1 hỏng · 3 cần sửa · 5 đạt)** cho 4 chiều: nhận diện sản phẩm · thao tác/chuyển động · chỉ đạo hình ảnh nhất quán · dựng/kết (chi tiết sản phẩm và chữ cuối đọc được, khớp nối hợp lý).
**Vì sao.** Clip ô tô bán được nhờ thấy rõ đúng sản phẩm và thấy thao tác thật; vai trò shot rõ giúp có đỉnh và có điểm hạ cánh.
**Nguồn.** `creative/commercial-product-video.md` (bất biến, vai trò shot, thang chấm, âm thanh), `creative/short-form.md` (cấu trúc 15/30/60 s, hook, giữ chân), `pipelines/cinematic/edit-director.md` (bảo vệ khoảnh khắc mạnh).

## 10. Cắt 1 bản dài thành nhiều clip ngắn (clip-factory)

**Kỹ thuật.**
1. **Nhận giọng toàn bộ bản dài trước** — transcript là bề mặt để tìm hook; scene detection chỉ để soát ranh giới hình.
2. **Lập danh sách ứng viên** với mốc vào/ra, câu hook, lý do, và chấm 5 tiêu chí: hook · mạch lạc · giá trị · năng lượng · hợp nền tảng.
3. **Phép thử đứng một mình:** người xem lạ vẫn hiểu. Loại/nới clip có đại từ treo ("cái này", "như em nói lúc nãy"), dẫn dắt dài trước ý chính, hoặc kết trước khi tới phần đắt.
4. **Đa dạng loại clip** — với xưởng ô tô: *hook* (câu gây tò mò), *thi công* (quy trình), *trước/sau*, *thông số/bằng chứng* (VLT, cản nhiệt, đo nhiệt), *cảm nhận khách/MC*, *giá/bảo hành/ưu đãi*. Không lấy toàn đoạn cùng năng lượng; trải đều các phần của bản dài.
5. **Số clip thực tế:** bản 15–30 phút → 3–6 clip mạnh; 30–60 phút → 5–10; >60 phút → 8–15. Ít mà mạnh hơn nhiều mà yếu.
6. **Mẫu chung cho cả lô:** cùng vùng chữ hook, vùng phụ đề, vị trí logo, độ dài fade; chỉ ghi đè từng clip khi thật cần.
7. **2–3 giây đầu mỗi clip:** mở bằng chuyển động / mặt / kết quả; phụ đề bắt đầu từ chữ đầu tiên; không có đoạn lặng sau khi ý đã xong.
8. **Khung từng clip:** 9:16 khi MC/chủ thể nằm gọn; nếu cắt dọc làm mất chi tiết thì **chia khung giữ nguyên 16:9 từng nguồn** (luật VF3) thay vì crop giữa bừa.
9. **Render từng clip là một việc riêng;** clip lỗi thì ghi lại và làm tiếp các clip khác; soát từng file (thời lượng, khung, không khung đen đầu, hook đúng giờ, phụ đề, tiếng).
**Lệnh.**
```powershell
# Cắt 1 clip (-ss trước -i: nhanh, vẫn chính xác khung vì có encode lại)
ffmpeg -y -ss 125.40 -to 158.90 -i "ban_dai.mp4" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k "clip_01.mp4"
# Cắt cả lô từ bảng clips.csv (cột: ten,vao,ra)
Import-Csv clips.csv | ForEach-Object { ffmpeg -y -ss $_.vao -to $_.ra -i "ban_dai.mp4" -c:v libx264 -crf 18 -c:a aac -b:a 192k "$($_.ten).mp4" }
```
**Vì sao.** Chọn theo lời và chấm điểm minh bạch cho ra lô clip đứng độc lập, đa dạng, thay vì một bản highlight cắt vụn.
**Nguồn.** `pipelines/clip-factory/idea-director.md`, `script-director.md`, `scene-director.md`, `edit-director.md`, `compose-director.md`.

## 11. Checkpoint duyệt (khớp luồng nháp → duyệt → CapCut)

**Kỹ thuật.** Chia việc thành các cổng; tại cổng cần duyệt thì **trình bày rồi dừng**, việc tiếp theo chỉ bắt đầu khi anh trả lời. Một lần đồng ý chỉ có hiệu lực cho đúng cổng đó, trừ khi anh nói rõ cho tự quyết cả chuỗi (ghi lại lúc anh nói).
Cổng của xưởng:
1. *(tuỳ việc)* Bảng lời → hình (mục 4) khi clip dài, nguồn rối, hoặc anh yêu cầu.
2. *(khi học kiểu mới từ clip mẫu)* Nháp mẫu 10–15 s: hook + 1 đoạn giữa, đủ giọng, nhạc, chữ, màu.
3. **Nháp đầy đủ** (bản nén để anh xem) — luôn có.
4. **Đưa vào CapCut** — chỉ sau khi anh duyệt nháp.
Mẫu trình duyệt: đường dẫn nháp · thời lượng/khung · nhạc đã chọn (tên, giấy phép) · chỗ còn trống và lý do · kết quả tự soát (mục 12) · việc cần anh quyết.
**Ghi tiến độ để làm tiếp:** việc dài (nhiều cảnh, render lâu) ghi file tiến độ trong thư mục dự án (cảnh nào xong, file nào đã render) để mất phiên vẫn làm tiếp từ đúng chỗ; giữ bản cũ khi sửa (`*_v2`, `*_truoc_sua_*`), không ghi đè.
**Vì sao.** Bắt lỗi ở nháp rẻ hơn sửa project CapCut đã có phần anh chỉnh tay.
**Nguồn.** `meta/checkpoint-protocol.md` (cổng duyệt, duyệt theo từng cổng, mẫu trước, tiếp tục từ tiến độ dở), `meta/video-reference-analyst.md` (Step 5 sample-first).

## 12. Tự soát như reviewer trước khi giao

**Kỹ thuật.**
- Mỗi phát hiện phải **chính xác** (chỉ được mốc giờ/khung/file cụ thể), **đủ** (thấy một lỗi thì quét hết lỗi cùng loại), **có cách sửa** ("chữ 0:41 ghi 'ĐÈN CHÍNH TITAN BLACK' nhưng cảnh là đèn zin → đổi thành 'ĐÈN ZIN NGUYÊN BẢN'"), không chê chung chung.
- Mức độ: **nghiêm trọng** (phải sửa trước khi giao) · **nên sửa** · **chi tiết nhỏ**. Tối đa 2 vòng tự sửa; còn lỗi thì giao kèm ghi chú rõ, không giấu.
- **Rủi ro slideshow:** nhiều cảnh cùng bố cục/cỡ cảnh, cảnh không có lý do tồn tại, chuyển động máy vô cớ, quá nhiều thẻ chữ → sửa.
- Phụ đề trùng y chữ pop up đang hiện cùng lúc → bỏ một bên.
- Soát bản xuất thật: probe kỹ thuật, ≥4 khung (hook, điểm cắt, đoạn có chữ, khung cuối), tiếng (giọng/nhạc có mặt, giọng to hơn nhạc), phụ đề, và "lời hứa" (đúng thứ anh duyệt, không tự hạ cấp — vd. video thật đổi thành ảnh tĩnh mà không báo).
**Lệnh soát.**
```powershell
# Khung đen, đứng hình
ffmpeg -i "out.mp4" -vf "blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-60dB:d=1.5" -an -f null - 2>&1 | Select-String "black_start|freeze_start"
# Độ to tổng (I) và đỉnh thật (Peak) — mục tiêu xưởng -14 LUFS, đỉnh ≤ -1 dBTP
ffmpeg -nostats -i "out.mp4" -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | Select-Object -Last 14
# Khung hình kiểm tra vùng an toàn TikTok 1080×1920 (đỏ = vùng bị giao diện che: trên 108, dưới 320, phải 120)
ffmpeg -y -ss 3 -i "out.mp4" -frames:v 1 -vf "drawbox=x=0:y=0:w=iw:h=108:color=red@0.35:t=fill,drawbox=x=0:y=ih-320:w=iw:h=320:color=red@0.35:t=fill,drawbox=x=iw-120:y=0:w=120:h=ih:color=red@0.35:t=fill" "vung_an_toan.png"
# Thông số file
ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_name,profile,width,height,avg_frame_rate,pix_fmt,sample_rate -of default=nw=1 "out.mp4"
```
Vùng an toàn khác: Reels trên 210 / dưới 310 / phải 84 · Shorts trên 120 / dưới 300 / phải 96 · chung mọi nền tảng: khung 900×1400 giữa màn.
**Thông số xuất đăng mạng:** H.264 High, level 4.2, 8–15 Mbps (dưới 5 Mbps bị nền tảng nén xấu), AAC 48 kHz, `-movflags +faststart`:
```powershell
ffmpeg -i "master.mov" -c:v libx264 -profile:v high -level 4.2 -crf 18 -maxrate 15M -bufsize 30M -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k -ar 48000 "giao.mp4"
```
**Nguồn.** `meta/reviewer.md` (CHAI: chính xác – đủ – có cách sửa; mức độ; 2 vòng; final review 5 mục; slideshow risk; trùng phụ đề), `pipelines/documentary-montage/compose-director.md` (bước 6 soát sau render), `pipelines/talking-head/compose-director.md` (Step 7 visual QA), `creative/short-form.md` (vùng an toàn, thông số tải lên).

## 13. Ghép nhiều clip – các bẫy kỹ thuật

- Trước khi ghép: cùng độ phân giải, cùng fps (CFR), cùng tỉ lệ khung; không bao giờ kéo giãn — thiếu thì pad hoặc crop (với xưởng: chia khung giữ 16:9).
- Ghép nhiều đoạn ngắn (10+) dễ lệch tiếng dần → đưa mọi đoạn về CFR trước; nhạc nền trải nhiều đoạn thì trộn **một track liền** rồi ghép sau, không cắt nhạc theo từng đoạn.
- `-c copy` chỉ khi chỉ cắt/ghép cùng codec; lỗi thì encode lại `-c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k`. Bản giao cuối dùng CRF 18–20.
- Phụ đề đốt vào hình trên Windows: escape ổ đĩa trong bộ lọc `subtitles` (`C\:/...`), màu ASS đủ 8 ký tự `&H00FFFFFF`.
- Nén nhạc theo giọng (ducking) mẫu: `sidechaincompress=threshold=0.02:ratio=9:attack=200:release=500` (giọng làm khoá). Nhạc dưới giọng khoảng -24 đến -28 LUFS; xưởng vẫn theo chuỗi `am-thanh-mc` và tổng -14 LUFS.
```powershell
ffmpeg -y -i mc.mp4 -i nhac.wav -filter_complex "[1:a]volume=0.5[m];[0:a]asplit=2[vo][key];[m][key]sidechaincompress=threshold=0.02:ratio=9:attack=200:release=500[duck];[vo][duck]amix=inputs=2:duration=first:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac duck.mp4
# Chuẩn độ to 2 lượt: lượt 1 đo, lượt 2 điền measured_* từ JSON
ffmpeg -i duck.mp4 -af loudnorm=I=-14:TP=-1:LRA=7:print_format=json -f null -
```
**Nguồn.** `creative/video-stitching.md` (checklist ghép, bẫy codec/VFR/lệch tiếng), `core/ffmpeg.md` (ducking, phụ đề, CRF).

## 14. Chỗ vênh với luật xưởng (luật xưởng THẮNG)

| OpenMontage nói | Luật xưởng áp dụng |
|---|---|
| Cinematic: thêm "film grain", 24 fps, letterbox 2.39:1 | Không grain; highlight PPF 50 fps 9:16 theo Prado v10; không letterbox cho clip MC/9:16. |
| Thiếu stock thì tự chuyển sang ảnh AI | Minh hoạ là hình thật đúng xe/đúng mã; thiếu thì **để trống + báo anh**; AI/icon chỉ khi anh cho hoặc khi không có hình thật đúng (luật voice-off). |
| Logo dán lên bề mặt chuyển động cần tracking | Không tracking 3D; chữ/logo đặt phẳng, cố định. |
| Con trỏ có vòng sáng/glow, light leak | Không glow/flare/light leak. |
| Âm thanh `clean_speech` -16 LUFS | Giọng MC theo skill `am-thanh-mc`; bản giao -14 LUFS, đỉnh ≤ -1 dBTP. |
| Phụ đề Inter/Montserrat 42 px, nền đen 75 % | Kiểu chữ theo luật đã duyệt (Auto365, GLV, typo_hook, chữ pop up 1–3 dòng × 3–5 chữ, "3M" thay bằng logo). |
| Auto reframe / crop giữa cho 9:16 | Chia khung luôn giữ nguyên 16:9 từng nguồn, không cắt mất chi tiết. |
| Làm mượt da (face_enhance) mặc định cho MC | Không tự áp; chỉ khi anh yêu cầu. |
| Mỗi giai đoạn đều dừng chờ duyệt, chọn Remotion/HyperFrames | Anh cho tự quyết các bước trung gian; cổng cứng là **nháp → duyệt → CapCut**; xưởng dựng bằng FFmpeg/Python rồi CapCut. |
| Thêm hiệu ứng chuyển cảnh/zoom để tăng nhịp | Khi sửa project CapCut: không tự thêm chuyển cảnh/zoom, chỉ sửa đúng phần anh nói. Bản nháp mới thì được dùng theo mục 6–7. |
| Gọi dịch vụ phân tích/stock/TTS trả phí | Không chạy dịch vụ trả phí khi anh chưa đồng ý; Pexels/Pixabay chỉ khi đã có key miễn phí. |
| Nhạc nền dùng lại / tạo bằng AI | Mỗi clip một bài mới, giấy phép miễn phí, mood sang trọng/thể thao/khoẻ; không lặp bài cũ. |

---

## Checklist soát trước khi giao

**Nội dung & minh hoạ**
- [ ] Bảng lời → hình đã khớp từng câu MC; hình thật đúng xe, đúng đời, đúng màu, đúng mã phim/sản phẩm.
- [ ] Chỗ thiếu hình đúng đã để trống và liệt kê trong báo cáo.
- [ ] Không mũi tên, không tracking 3D, không glow/flare, không grain (highlight); không dùng mặt MC làm minh hoạ.
- [ ] Mỗi source dùng ≤2–3 lần; hai shot liền nhau không trùng chủ thể + cỡ cảnh.
- [ ] Biển số, biển chữ/bảng thông báo lộ trong cảnh đã làm mờ.
- [ ] Insert sản phẩm thấy trọn sản phẩm, đủ sáng, rõ logo.

**Dựng & nhịp**
- [ ] Khung 1 có chuyển động; chữ hook hiện trong 0,5 s; giọng/nhạc vào ngay.
- [ ] Không cắt giữa từ; không đoạn lặng >1,5 s ngoài chủ ý; giữ nhịp thở 0,3–0,8 s.
- [ ] Không 3 shot cùng độ dài liên tiếp; clip dọc không giữ tĩnh >3 s.
- [ ] Cắt quan trọng rơi trên phách; có tối đa một khoảng lặng nhạc có chủ ý; nhạc fade ra cuối.
- [ ] ≤4 kiểu chuyển cảnh; J/L-cut ở các điểm nối khó; không freeze frame cuối.
- [ ] Thao tác thi công đọc được (tay + điểm tiếp xúc + kết quả), không bị speed ramp che mất.

**Màu**
- [ ] Một tông cho cả clip; các máy đã khớp (so YAVG/UAVG/VAVG); không nhảy màu ở điểm nối.
- [ ] Da người tự nhiên; màu sơn xe/độ tối phim đúng thực tế; chữ tương phản ≥4,5:1.

**Chữ**
- [ ] Chính tả, dấu tiếng Việt, tên sản phẩm (3M → logo, CR BLK, Crystalline…) đúng; ASR đã qua từ điển sửa.
- [ ] Chữ nằm trong vùng an toàn (đã xuất ảnh kiểm tra), không che mặt MC/chi tiết xe, né logo góc trên trái.
- [ ] Phụ đề không trùng y chữ pop up cùng lúc.

**Âm thanh**
- [ ] Giọng MC qua chuỗi `am-thanh-mc`, rõ hơn nhạc; không bụp/tách ở điểm cắt (fade 5–10 ms).
- [ ] Tổng -14 LUFS, đỉnh ≤ -1 dBTP (đo bằng `ebur128`); nhạc là bài mới, có giấy phép.

**Kỹ thuật file**
- [ ] ffprobe: đúng khung (1080×1920 / 1920×1080), fps đúng (30, hoặc 50 cho highlight), H.264 High yuv420p, AAC 48 kHz, có `faststart`.
- [ ] Không khung đen đầu/giữa, không đứng hình (`blackdetect`, `freezedetect`); thời lượng khớp kế hoạch.
- [ ] Đã xem ≥4 khung: hook, điểm cắt, đoạn có chữ, khung cuối.

**Bàn giao**
- [ ] Đây là **nháp**: gửi đường dẫn + tóm tắt + chỗ trống + kết quả soát; chưa đụng CapCut.
- [ ] Chỉ đưa vào CapCut sau khi anh duyệt; khi sửa project chỉ sửa đúng phần anh nói, soát diff trước khi lưu.
