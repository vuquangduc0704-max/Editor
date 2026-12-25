---
name: am-thanh-mc
description: "Xử lý âm thanh giọng MC cho clip: lọc tạp âm AI (DeepFilterNet) tự chọn mức theo nền ồn từng file, chặn ù điện, vá kịch đỉnh/tiếng tách, hạ ồn khoảng nghỉ mềm, EQ thích nghi cho giọng trong và rõ (cắt đục, thêm độ rõ 2–5 kHz), khử xì, nén 2 tầng, chuẩn độ to, soát ĐẠT/CẦN NGHE LẠI kèm ảnh phổ trước/sau và file nghe A/B. Dùng khi người dùng nói 'âm thanh', 'giọng MC', 'lọc ồn', 'tạp âm', 'giọng rè/đục/xì/nhỏ', 'chỉnh tiếng', 'voice rõ hơn', hoặc khi dựng clip có người dẫn nói (gắn vào build.py của dự án)."
---

# Âm thanh giọng MC — trong, rõ, sạch ồn

Skill của con AI anh tạo (repo `vuquangduc0704-max/Editor`), làm 09/12/2026 theo yêu cầu: giọng MC nghe trong và rõ hơn, hạn chế tối đa tiếng ồn/tạp âm.
**Không sửa skill `edit-auto365`** (chủ khác) — gắn vào `build.py` của từng DỰ ÁN (mục dưới).
Lý thuyết, thứ tự chuỗi, bảng lỗi hay gặp, mẹo thu âm: `references/quy-trinh-am-thanh.md`.

Script: `scripts/giong_mc.py` (Python 3.10+, numpy, scipy, Pillow, ffmpeg ≥ 6; DeepFilterNet 0.5.6 tự tải nếu thiếu, kiểm SHA-256).
`<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe`. deep-filter: thiếu thì tự tải lần đầu (`--install`).

## Chuỗi xử lý (tự động, mỗi file tự đo và chọn thông số riêng)
| # | Tầng | Làm gì | Vì sao |
|---|---|---|---|
| 0 | Đo | nền ồn (10 % khung yên nhất), mức giọng, SNR, LUFS, đỉnh, ù 50/60 Hz, kịch đỉnh, tiếng tách, phổ giọng theo octave | không đo thì không biết lọc bao nhiêu — lọc kịch là méo |
| 1 | Sửa nguồn | nâng giọng nhỏ về -23 LUFS · highpass 70/85 Hz · chặn ù 4 hài (chỉ khi nhô > 10 dB) · adeclip · adeclick | ù/rền làm mạng AI hiểu nhầm là giọng |
| 2 | Lọc AI | DeepFilterNet, mức giảm = nền ồn − đích (nhe/vua/manh: trần 12/18/24 dB từ v2), không post-filter; vá lỗ 10 ms im tuyệt đối | giữ phụ âm, không "robot" |
| 3 | Ồn dư | expander mềm theo đường bao RMS, ngưỡng = nền + 6…10 dB, sàn -14 dB | dập ồn khoảng nghỉ, không bập bùng như gate |
| 4 | EQ thích nghi | so phổ giọng với đích LTASS-phát thanh: cắt đục 280 Hz, hộp 550 Hz; thêm rõ 3,2 kHz; khí 9,5 kHz (chỉ khi không xì); kẹp ±4 dB | giọng trong, rõ chữ, không chói |
| 5 | Khử xì | deesser, cường độ theo độ xì đo được | s/x/ch không rít sau khi thêm rõ |
| 6 | Động + độ to | v2: 1 tầng 2:1 (nguồn đã ép bẹp → không nén), chuẩn -16 LUFS (giọng riêng), chặn đỉnh -1,5 dBTP | giọng đều, nghe rõ trên điện thoại |
| 7 | Soát | nền ồn ≤ giọng − 40 LU, SNR ≥ 32 dB, không kịch đỉnh, không ăn chữ, lỗ vá ≤ 40 → **ĐẠT / CẦN NGHE LẠI / KHÔNG THẤY GIỌNG** | |

Chế độ `auto`: SNR < 30 → manh, < 42 → vua, còn lại nhe; soát báo nền ồn còn cao → **tự chạy lại 1 mức mạnh hơn**.
File không có giọng (b-roll gió, xe chạy — lọc AI gỡ > 6 LU) → không kéo độ to, báo "KHÔNG THẤY GIỌNG".

## Dùng
```
<python> scripts/giong_mc.py --do <file>                         # chỉ đo + chẩn đoán, gợi ý mức
<python> scripts/giong_mc.py <file> [out.wav] --bao-cao --ab     # xử lý 1 file + ảnh phổ + file nghe A/B
<python> scripts/giong_mc.py --hang-loat <thư mục|file…> --ra <thư mục> [--bao-cao]   # cả thư mục MC
   tuỳ chọn: --muc auto|nhe|vua|manh   --lufs -16   --tp -1.5
<python> scripts/giong_mc.py --selftest | --install
```
Ra: `<tên>_giong.wav` (48 kHz stereo 24-bit) · `--bao-cao` → `.json` (đo trước/sau, EQ đã dùng) + `_pho.png` (phổ trước trên / sau dưới) ·
`--ab` → `_AB.wav` (từng đoạn 4 s: gốc rồi đã xử lý, cùng độ to để so công bằng).

## Bản v2 (21/12/2026) — anh báo giọng cắt từ source nghe ỒN, VANG, RÈ, phải chỉnh tay lại
Đo trên nguồn thật (Territory Sony, GLV) tìm ra nguyên nhân, đã sửa:
| Lỗi bản v1 | Hậu quả | v2 |
|---|---|---|
| Nén 4:1 + 2:1 trong giong_mc, rồi build nén thêm 2,5:1 (`cut_voice`, `voice_pieces`), rồi loudnorm 1 lượt (động) | giọng bị ép bẹp, tiếng phòng/đuôi chữ bị kéo lên → nghe **vang, ồn**, hài méo lộ ra → **rè** | 1 tầng 2:1 duy nhất (bỏ hẳn khi nguồn đã ép bẹp); `GM.gan_vao(E)` thay `cut_voice`/`final_mix` (chỉ chỉnh độ to tuyến tính + chặn đỉnh); `GM.voice_piece` cho track VOICE CapCut |
| Nguồn Sony thu NÓNG (-7 LUFS, độ động 7 dB, 1,7 % mẫu sát trần −1,5 dB = limiter máy ép) không được nhận ra | méo có sẵn bị EQ +4 dB 3,2 kHz đẩy lên | đo `squashed` (mẫu sát trần + độ động); bị ép → EQ nửa lực, không thêm khí, không nén; báo anh hạ gain lần quay sau |
| "Tiếng tách" đếm bằng \|diff\|>0,5 → nguồn nóng ra 122 "tách" giả → chạy adeclick trên giọng sạch | thêm lạo xạo | chỉ đếm gai đơn lẻ lệch hẳn nội suy 2 bên |
| Trộn 2 kênh `-ac 1` (+3 dB) trên nguồn nóng → chạm 0 dBFS, ghi 16-bit | kịch đỉnh trước lọc AI | đưa nguồn về −23 LUFS trước (cả HẠ nguồn nóng), trung gian float |
| GLV: 2 kênh là 2 MIC KHÁC NHAU (tương quan 0,03–0,4) bị cộng chung | vang + lược tần | `pick_channel`: 2 kênh khác nhau → lấy 1 kênh có giọng to + sạch nhất |
| Lọc AI trần 34 dB + post-filter | giọng "nước/kim loại", ăn đuôi chữ | trần 12/18/24 dB, bỏ post-filter |
| Không có khử vang | | thêm WPE (`dereverb`, tuyến tính, không méo) trước lọc AI — mic cài áo gần như không vang nên gỡ ~0 dB là đúng |
Số đo: GLV C0827/C0840 nền ồn −30/−31 → −34/−33 LU, độ động 9,9/10,0 → 10,3/10,8 dB (ít ép hơn); Sony C0390 giữ nền −47 LU, giữ đuôi chữ.
Lưu ý CapCut: anh hay bật **Chuẩn hoá độ to (−23)** + kéo âm lượng VOICE **3,98 (+12 dB)** — khi thay file giọng tại chỗ phải giữ
đúng LUFS file cũ (CapCut lưu sẵn số đo) và đỉnh ≤ file cũ, không thì vỡ tiếng. Mẫu: `D:\Clip Ai\2026-12-18_Territory_3M\work\am_thanh_v2_1221.py`.

## Gắn vào bản dựng edit-auto365 (sửa build.py của DỰ ÁN, không sửa skill)
Thêm ngay dưới dòng `import e365 as E` trong `<dự án>/work/build.py`:
```python
sys.path.insert(0, r"<repo Editor>\.claude\skills\am-thanh-mc\scripts")   # điền đường dẫn thật; máy anh: C:\Users\banhm\Documents\ChatGPT\IT\Editor-publish
import giong_mc as GM; GM.gan_vao(E)   # v2: thay voice_source + cut_voice + final_mix (không nén chồng)
```
Và trong `voice_pieces` của build.py, thay lệnh ffmpeg `highpass,volume,acompressor…,alimiter` bằng `GM.voice_piece(src, vol, f)`.
`DENOISE` giữ nguyên ("auto" → tự mức, "strong" → manh, "soft" → nhe, None → giữ tiếng gốc). Bản dựng in 1 dòng/file
(mức, dB giảm, EQ, ĐẠT/CẦN NGHE LẠI). Ra -20 LUFS; `cut_voice` v2 chỉ chỉnh về -17 + chặn đỉnh, không nén thêm.
Track VOICE trong CapCut trỏ vào chính file đã xử lý này → **tắt "Giảm tiếng ồn" của CapCut** cho track VOICE (lọc 2 lần = méo).
Cache ở `output/denoise/*_giongmc.wav`; đổi chuỗi xử lý → tăng hậu tố `v1` trong `voice_source` để dựng lại.

## Quy trình em làm với mỗi clip có MC
1. `--do` cả thư mục MC → xem bảng: file nào SNR thấp, ù, kịch đỉnh (kịch đỉnh nhiều → báo anh chỉnh gain máy/mic lần quay sau).
2. Gắn vào build.py dự án (mục trên), dựng nháp như cũ.
3. File "CẦN NGHE LẠI" → chạy `--bao-cao --ab`, **xem ảnh phổ** (giọng là các vạch hài cong; ồn là mảng mịn đều / vạch ngang thẳng);
   ăn chữ → `--muc nhe`; còn ồn → `--muc manh`. Ghi mức chốt vào `brief.md`.
4. Báo anh khi giao: mỗi file mức nào, giảm bao nhiêu, còn file nào cần anh nghe (kèm đường dẫn `_AB.wav`).

## Đã đo trên giọng MC thật (09/12/2026)
VF3 × 3M, Sony (mic thu nóng, -7 LUFS, SNR 18–26 dB, giọng mỏng + tối: 2–4 kHz thiếu 4–8 dB):
nền ồn so giọng **-17 → -40 LU**, SNR **18 → 40 dB**, EQ tự thêm rõ +4 dB / khí +3 dB; C9869 (SNR 25) tự nâng vua → manh, ĐẠT.
Cả thư mục 113 file: 19 file MC → 17 ĐẠT + 2 sát ngưỡng (-38 LU); 84 file thi công không lời → KHÔNG THẤY GIỌNG đúng.
Pocket ngoài trời không có giọng → báo KHÔNG THẤY GIỌNG, không khuếch đại ồn.

## Học từ OpenMontage (11/12/2026)
Đọc thư viện `OpenMontage/` (chỉ đọc) → `references/hoc-openmontage.md`: mức nhạc/SFX so giọng, duck theo giọng (thông số + lỗi attack chậm/bơm),
khoét nhạc 2–4 kHz, chọn đoạn nhạc theo năng lượng, nhạc theo đoạn, lỗi ffmpeg khi trộn (`amix normalize=0`, fade trước `adelay`, `aresample` sau loudnorm),
độ to theo nền tảng, chuỗi xử lý giọng AI + duyệt mẫu giọng, phụ đề khớp giọng, mốc SFX. **Luật cũ của skill và luật anh chốt vẫn thắng** — chỗ vênh chỉ ghi chú.
Công cụ mới `scripts/tron_nhac.py` — trộn nhạc dưới giọng MC: mức nhạc theo LU đo được (khi nói -20 LU, nghỉ dài -10 LU), nhạc hạ trước chữ đầu 0,12 s,
giữ duck qua khoảng nghỉ < 1,2 s (không bơm), khoét nhạc 3 kHz, tổng -14 LUFS / đỉnh thật ≤ -1,5 dBTP, soát bằng ebur128:
```
<python> scripts/tron_nhac.py <giọng_đã_xử_lý.wav|mp4> <nhạc> -o mix.wav [--stem] [--video clip.mp4] [--duoi 20] [--nghi 10]
<python> scripts/tron_nhac.py --selftest
```
Đã thử trên VF3 C9859 + nhạc Mixkit: -14,0 LUFS, đỉnh thật -5…-2,8 dBTP, nhạc dưới giọng 19,3–20,5 LU khi nói, 10,3 LU khi nghỉ → ĐẠT.
Không thay `final_mix` của edit-auto365 (skill khác); dùng khi trộn tay / nghe thử nhạc / gắn vào build.py của DỰ ÁN nếu anh muốn.
