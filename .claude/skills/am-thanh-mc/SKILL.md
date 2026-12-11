---
name: am-thanh-mc
description: "Xử lý âm thanh giọng MC cho clip: lọc tạp âm AI (DeepFilterNet) tự chọn mức theo nền ồn từng file, chặn ù điện, vá kịch đỉnh/tiếng tách, hạ ồn khoảng nghỉ mềm, EQ thích nghi cho giọng trong và rõ (cắt đục, thêm độ rõ 2–5 kHz), khử xì, nén 2 tầng, chuẩn độ to, soát ĐẠT/CẦN NGHE LẠI kèm ảnh phổ trước/sau và file nghe A/B. Dùng khi người dùng nói 'âm thanh', 'giọng MC', 'lọc ồn', 'tạp âm', 'giọng rè/đục/xì/nhỏ', 'chỉnh tiếng', 'voice rõ hơn', hoặc khi dựng clip có người dẫn nói (gắn vào build.py của dự án)."
---

# Âm thanh giọng MC — trong, rõ, sạch ồn

Skill của con AI anh tạo (repo `vuquangduc0704-max/Editor`), làm 09/12/2026 theo yêu cầu: giọng MC nghe trong và rõ hơn, hạn chế tối đa tiếng ồn/tạp âm.
**Không sửa skill `edit-auto365`** (chủ khác) — gắn vào `build.py` của từng DỰ ÁN (mục dưới).
Lý thuyết, thứ tự chuỗi, bảng lỗi hay gặp, mẹo thu âm: `references/quy-trinh-am-thanh.md`.

Script: `scripts/giong_mc.py` (Python 3.10+, numpy, scipy, Pillow, ffmpeg ≥ 6; DeepFilterNet 0.5.6 tự tải nếu thiếu, kiểm SHA-256).
Máy anh: `<python>` = `D:\Clip Ai\.venv\Scripts\python.exe`, deep-filter có sẵn ở `D:\Clip Ai\bin\deep-filter.exe`.

## Chuỗi xử lý (tự động, mỗi file tự đo và chọn thông số riêng)
| # | Tầng | Làm gì | Vì sao |
|---|---|---|---|
| 0 | Đo | nền ồn (10 % khung yên nhất), mức giọng, SNR, LUFS, đỉnh, ù 50/60 Hz, kịch đỉnh, tiếng tách, phổ giọng theo octave | không đo thì không biết lọc bao nhiêu — lọc kịch là méo |
| 1 | Sửa nguồn | nâng giọng nhỏ về -23 LUFS · highpass 70/85 Hz · chặn ù 4 hài (chỉ khi nhô > 10 dB) · adeclip · adeclick | ù/rền làm mạng AI hiểu nhầm là giọng |
| 2 | Lọc AI | DeepFilterNet, mức giảm = nền ồn − đích (nhe/vua/manh: trần 18/26/34 dB), post-filter nhẹ; vá lỗ 10 ms im tuyệt đối | giữ phụ âm, không "robot" |
| 3 | Ồn dư | expander mềm theo đường bao RMS, ngưỡng = nền + 6…10 dB, sàn -14 dB | dập ồn khoảng nghỉ, không bập bùng như gate |
| 4 | EQ thích nghi | so phổ giọng với đích LTASS-phát thanh: cắt đục 280 Hz, hộp 550 Hz; thêm rõ 3,2 kHz; khí 9,5 kHz (chỉ khi không xì); kẹp ±4 dB | giọng trong, rõ chữ, không chói |
| 5 | Khử xì | deesser, cường độ theo độ xì đo được | s/x/ch không rít sau khi thêm rõ |
| 6 | Động + độ to | nén 4:1 bắt đỉnh + 2:1 làm đều, chuẩn -16 LUFS (giọng riêng), chặn đỉnh -1,5 dBTP | giọng đều, nghe rõ trên điện thoại |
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

## Gắn vào bản dựng edit-auto365 (sửa build.py của DỰ ÁN, không sửa skill)
Thêm ngay dưới dòng `import e365 as E` trong `<dự án>/work/build.py`:
```python
sys.path.insert(0, r"C:\Users\banhm\Documents\ChatGPT\IT\Editor-publish\.claude\skills\am-thanh-mc\scripts")
import giong_mc as GM; E.voice_source = GM.voice_source   # giọng MC: chuỗi am-thanh-mc thay lọc mặc định
```
`DENOISE` giữ nguyên ("auto" → tự mức, "strong" → manh, "soft" → nhe, None → giữ tiếng gốc). Bản dựng in 1 dòng/file
(mức, dB giảm, EQ, ĐẠT/CẦN NGHE LẠI). Ra -20 LUFS để `cut_voice` của build chuẩn tiếp (-17) — nén chồng nhẹ, không bơm.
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
