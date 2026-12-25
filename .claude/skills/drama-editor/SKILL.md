---
name: drama-editor
description: Produce cinematic relationship drama videos from text-only scripts using available AI production and video editing tools.
disable-model-invocation: true
argument-hint: "[script-path or script-text]"
---

# /drama-editor: kịch bản chữ → phim ngắn tâm lý, dọc 9:16

Đầu vào: `$ARGUMENTS` là kịch bản dán thẳng, hoặc đường dẫn TXT / MD / DOCX (nhiều file = nhiều tập). Trống thì xin kịch bản, không xin footage.
Không cần diễn viên, voice, nhạc, storyboard. Mọi thứ chạy trên máy, 0 đồng; chỉ lời thoại được gửi lên Microsoft để đọc và nhạc tải từ Mixkit.

Bộ máy: `python .claude/skills/drama-editor/scripts/drama.py …` (tự chuyển sang môi trường `E:\AI-Drama\.venv` hoặc `%LOCALAPPDATA%\drama-editor\.venv` nếu có). Chạy từ gốc repo Editor. Máy chưa có môi trường riêng đó: gọi bằng `OpenMontage\.venv\Scripts\python.exe`, đủ cho `--mode motion`; chỉ `--mode film` mới cần `drama.py setup`.

## Sau khi người dùng duyệt: đưa vào CapCut
Người dùng tạo project CapCut trống và tắt CapCut → `python scripts/drama.py capcut <id> "<tên project>"`. Lệnh tự tách lớp, tự soát với bản duyệt, từ chối ghi vào project đã có nội dung. Báo người dùng ngay khi mở được. Sau đó không sửa project nếu không được yêu cầu.

## Chọn kiểu (mặc định: Motion Storytelling)

- `--mode motion` (mặc định, anh chọn 16/12/2026): phim hoạt hình vector dựng bằng code: nhân vật biểu cảm + nhép miệng theo giọng, màn hình chat/story, ẩn dụ, chữ động. 78 s dựng xong trong ~5 phút, không cần GPU. Chỉ khung 9:16.
  **Làm theo `references/motion-storytelling.md`**, bỏ qua quy trình phim AI bên dưới.
- `--mode film`: người AI giả thật (ảnh/video sinh trên GPU). Chỉ dùng khi người dùng yêu cầu rõ; demo đầu bị chê "không ổn lắm".
- File có nhiều "Kịch bản 1: … Kịch bản 2: …" được tự tách; `--episode 1,3` để làm riêng vài tập.

## Quy trình phim AI (`--mode film`)

1. `drama.py audit`. LEVEL in ở dòng cuối. Thiếu model → `drama.py setup` (miễn phí, ~33 GB).
2. Kịch bản dán thẳng: ghi **nguyên văn** ra file `.txt` UTF-8 rồi chạy, tránh hỏng dấu và dấu nháy.
   `drama.py run "<file>" --id <ten-ngan> [--series "Tên series"] --until storyboard`
3. **Vai đạo diễn (bước quyết định chất lượng).** Máy chỉ suy bằng từ khoá; đọc `references/dao-dien.md` rồi sửa tại chỗ:
   - `script/structured_script.json`: giới tính suy đoán, địa điểm (`location_key`), `emotion`, `beat` (một câu `climax`), `keywords` (1–3 cụm vàng). KHÔNG sửa `text`.
   - `characters/character_bible.json`: tuổi, tóc, trang phục đúng kịch bản (tiếng Anh), tính cách, cử chỉ.
   - Chạy `drama.py resume <id> --until storyboard`, rồi sửa `storyboard/storyboard.json`: `visual_prompt`, `motion_prompt` theo đúng nội dung từng câu, đặt `director_reviewed: true`.
   Sửa theo thứ tự trên: đổi file trước sẽ sinh lại file sau (bản cũ cất ở `logs/`).
4. `drama.py resume <id> --until images` (~1 phút/shot). **Xem** `assets/images/*.png`: tay/mặt méo, sai người, sai trang phục → sửa prompt shot đó hoặc `drama.py redo <id> SH03`.
5. `drama.py resume <id>` (chạy nền; demo 6 shot mất 44 phút khi máy đang chạy việc khác): video → tiếng → preview → QC → final. Preview có lỗi kỹ thuật thì không render final.
6. Xem `qc/contact.jpg`, rồi ghi kết quả thật: `drama.py review <id> visual_continuity=PASS lip_visibility=PASS emotional_pacing=PASS --note "…"`.
   Không xem thì để UNVERIFIED. Không gọi là "đạt chất lượng điện ảnh" chỉ vì FFprobe qua.
7. Báo: đường dẫn `output/final.mp4`, LEVEL thật theo từng shot, mục FAIL/UNVERIFIED, nhạc đã dùng. Nhắc bật nhãn "nội dung do AI tạo" khi đăng.

Không hỏi xác nhận từng bước. Chỉ hỏi khi cần API key, tốn tiền, xoá dữ liệu, hoặc gửi dữ liệu tới dịch vụ mới.

## LEVEL

| | Khi nào | Hình |
|---|---|---|
| A | có model ảnh + video trên GPU | ảnh khoá giữ mặt → video chuyển động (FastWan 5B). Chưa có lip-sync: giấu miệng người nói |
| B | chỉ có model ảnh | ảnh AI + máy quay ảo có chiều sâu |
| C | chỉ FFmpeg + Python | nhân vật vẽ phẳng + máy quay ảo + thoại |
| D | thiếu FFmpeg / giọng / font | dừng, báo thiếu gì, không tạo file giả |

`--max-level B` hoặc `C` để ra bản nháp nhanh. Shot hỏng ở A (kể cả video làm biến dạng mặt sau 3 lần thử) tự hạ xuống B và ghi ở `assets/levels.json`.

## Luật cứng

- Lời thoại giữ nguyên từng chữ. Dài quá mục tiêu thì báo và đề xuất rút, không tự cắt, không ép đọc nhanh.
- Không tự dùng API trả phí dù có key. Không clone giọng người thật, không dựng mặt người thật. Không tải video mạng xã hội.
- Không tự `git push`. `projects/` nằm ngoài git.
- Tư liệu nào cũng có dòng trong `asset_manifest.json` (nguồn, tác giả, giấy phép, có phải AI không).
- Nhạc mỗi phim một bài (sổ `E:\AI-Drama\nhac_da_dung.json`).

Tuỳ chọn: `--aspect 16:9|3:4|1:1`, `--crf`, `--bgm emotional_piano|cinematic_ambient|soft_suspense|psychological_tension|emotional_resolution`. Mặc định ở `config.json`.
Kiểm thử: `E:\AI-Drama\.venv\Scripts\python.exe .claude/skills/drama-editor/tests/test_drama.py` (không cần GPU).
