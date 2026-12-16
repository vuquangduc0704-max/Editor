# Vai đạo diễn: sửa bản nháp của máy

## 1. Kịch bản
- Một `climax` duy nhất: câu đắt nhất. Máy ngắt nhạc, thêm khoảng lặng 0,55 s trước và 0,7 s sau câu đó.
- `emotion`: normal, happy, confused, frustrated, angry, disappointed, sad, regretful, calm. Quyết định tốc độ/cao độ giọng và nét mặt. Cùng một người đừng nhảy cảm xúc quá xa giữa hai câu liền nhau.
- Không ép làm hoà nếu kịch bản không viết vậy.

## 2. Viết `visual_prompt` (tiếng Anh)
Thứ tự quyết định kết quả: **hành động + tư thế → cảm xúc → hướng nhìn → cỡ cảnh → tuổi, trang phục, tóc → ánh sáng → nơi chốn → phong cách**.
- Hành động cụ thể ("lifting his eyes from a smartphone, caught off guard"), không viết ý trừu tượng ("misunderstanding").
- Trục 180°: `screen_side: left` luôn nhìn sang phải, `right` nhìn sang trái. Một mặt trong khung thì máy tự lật ảnh nếu ngược.
- Cảnh hai người: mở đầu bằng "man and woman, two people …", tả mỗi người thật ngắn.
- Người ĐANG NÓI (`speaker`) không được để miệng chính diện: PROFILE, BACK, HIDE (tay che miệng), ECU (chỉ khung ngang), hoặc quay người nghe.
- OTS: model hay bỏ người ở tiền cảnh, chỉ còn người nghe. Chấp nhận được; cần chắc thì đổi sang cận người nghe.
- Trang phục lệch giữa các shot: nhắc lại đúng câu tả trong bible, bỏ chi tiết thừa; `negative_prompt` của shot thêm món bị mọc ra ("cardigan on man").
- Không chữ, biển hiệu, màn hình có nội dung trong ảnh (model viết sai chữ).

## 3. Viết `motion_prompt`
- Một chuyển động nhỏ mỗi shot. Người trong khung: "eyes stay open, lips stay closed".
- Tránh mọi chữ "blink", "sigh", "breathes out": ra nhắm mắt, ngáp. Tránh đi lại, quay người, cầm nắm phức tạp: dễ méo tay.
- Máy quay: "Slow push in", "Locked-off camera with slight handheld sway". Không rung, không xoay.

## 4. Soát ảnh trước khi làm video
Tay đủ ngón, mắt cùng hướng, đúng áo, đúng ngày/đêm, đúng số người. Độ giống khuôn mặt máy in ra: ≥ 0,5 tốt; 0,36–0,5 xem bằng mắt; < 0,36 làm lại.

## 5. Thời gian (RTX 4060 8 GB)
Xem `logs/run.log` và `production_state.json` (trường `seconds`) của dự án gần nhất để ước lượng; đừng đoán.

## Bài học khi dựng skill (16/12/2026)
- SDXL-Lightning 8 bước ít nghe mô tả góc máy: ai cũng nhìn thẳng ống kính. Bản 26 bước, cfg 6 mới ra góc nghiêng, ánh đêm.
- IP-Adapter bật từ đầu thì ép tư thế ảnh thẻ → chỉ bật từ 54 % số bước.
- GPU 8 GB: UNet fp16 tràn VRAM 140 s/ảnh; ép fp8 còn 9 s (8 bước).
- FastWan gắt màu, há miệng, nhắm mắt, mọc đạo cụ: chữa bằng mô tả sạch (không "blink", không nhắc tên đạo cụ) + khớp màu về ảnh khoá + tự thử hạt khác khi mặt lệch (`video.tries`, `video.face_keep`). Đã thử và BỎ: giảm nhiễu đầu vào (sinh đốm trắng như tuyết), kéo về ảnh khoá `video.hold` 0,4 (vân lưới) → để 0.
- FastWan nhảy tương phản ở vài khung đầu → bỏ 6 khung đầu mỗi clip.
- PyAV ≥ 17 làm faster-whisper 1.2.1 hỏng (`metadata_errors`) → ghim `av<17`.
- Model đặt ở ổ E (SSD); ổ D từng hỏng file hàng loạt.
