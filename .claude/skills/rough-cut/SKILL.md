---
name: rough-cut
description: "Lên bản cắt thô và xuất MP4 dọc 9:16 từ một clip review ô tô hoặc footage gara trên Windows. Dùng khi cần rà khoảng lặng, đề xuất timecode cắt, chỉnh khung MC hoặc chi tiết xe, hay render bản dựng nháp bằng FFmpeg."
disable-model-invocation: true
---

# Dựng thô video dọc

Chạy tại thư mục gốc repo Editor bằng Claude Code trên PC. Cần Python 3.10+, FFmpeg (có libx264) và FFprobe trong PATH. Dùng script `.claude/skills/rough-cut/rough_cut.py`. Mỗi lượt xử lý một file nguồn. Nếu có nhiều file và brief chưa chỉ rõ clip, liệt kê tên rồi yêu cầu chọn.

## Lập bản cắt

1. Xác định file nguồn trong `input/` hoặc từ đường dẫn anh cung cấp. Kiểm tra phiên bản Python, FFmpeg và FFprobe nếu chưa biết môi trường.
2. Chạy lệnh sau. Đặt tên báo cáo mới cho mỗi lần phân tích. Nếu tiếng nền gara lấn giọng hoặc phát hiện quá nhiều khoảng lặng, điều chỉnh ngưỡng rồi kiểm tra lại.
   ```powershell
   python .claude/skills/rough-cut/rough_cut.py analyze "input/clip.mp4" "output/clip-silence.json" --noise-db -35 --min-silence 0.45
   ```
3. Tạo `output/cut-plan.md` với tên clip, timecode vào/ra, lý do cắt và ghi chú crop. Giữ nhịp lấy hơi tự nhiên. Ưu tiên giữ trọn hook, lời MC và thao tác kỹ thuật đang minh họa. Dùng transcript hoặc khung hình khi có thể kiểm tra. Nếu chỉ có dữ liệu âm lượng, ghi rõ khoảng lặng là ứng viên. Đánh dấu timecode cần anh kiểm tra nếu chưa xác định được bố cục.
4. Cho anh xem bản cắt và đợi duyệt phạm vi trước khi render. Render ngay nếu anh đã duyệt các phạm vi hoặc giao rõ quyền tự chọn.

## Render bản dựng nháp

1. Lưu các đoạn **giữ lại** vào JSON theo thứ tự phát. Dùng giây tính từ đầu tệp nguồn. `crop_x` và `crop_y` đi từ 0 đến 1, mặc định 0.5. Chỉnh theo từng đoạn để giữ mặt MC hoặc hạng mục trên xe.
   ```json
   {"keep":[{"start":0.2,"end":5.8,"crop_x":0.5},{"start":7.1,"end":12.4,"crop_x":0.7}]}
   ```
2. Chọn tên MP4 mới. Giữ nguyên file nguồn.
   ```powershell
   python .claude/skills/rough-cut/rough_cut.py render "input/clip.mp4" "output/clip-rough-cut.mp4" --cuts "output/clip-kept.json"
   ```
3. Dùng FFprobe kiểm tra codec H.264, kích thước 1080×1920, thời lượng và track tiếng khi nguồn có tiếng. Xem lại bố cục tại các điểm đánh dấu nếu có thể trích và xem frame. Trả đường dẫn MP4, bản cắt và timecode cần xem. Giữ footage và bản xuất trên PC.
