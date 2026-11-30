---
name: rough-cut
description: "Dựng thô và ghép clip review ô tô hoặc footage gara theo thứ tự tên file. Tự rà và duyệt timecode rồi render MP4 ngang 16:9 hoặc dọc 9:16 bằng FFmpeg trên Windows."
disable-model-invocation: true
---

# Dựng thô video

Chạy tại thư mục gốc repo Editor bằng Claude Code trên PC. Cần Python 3.10+, FFmpeg có libx264 và FFprobe trong PATH. Dùng script `.claude/skills/rough-cut/rough_cut.py`.

Dùng `16:9` (1920×1080) khi người dùng yêu cầu khung ngang và `9:16` (1080×1920) khi yêu cầu khung dọc. Mặc định dùng `9:16` nếu chưa chỉ định. Khi cần cả hai, dùng chung quyết định cắt và rà lại vị trí crop cho từng khung. Lưu hai JSON nếu cần crop khác nhau.

## Phân tích nguồn

1. Dùng thư mục `input/` mặc định hoặc đường dẫn người dùng cung cấp. Với thư mục, lấy các file video trực tiếp bên trong và xếp tự nhiên theo tên, chẳng hạn `clip1.mp4 → clip2.mp4 → clip10.mp4`. Với đường dẫn một file, xử lý file đó. Dùng tên báo cáo và bản xuất mới cho mỗi lượt chạy.
2. Phân tích thời lượng, track tiếng và ứng viên khoảng lặng. Dùng báo cáo để xác định thứ tự clip chính thức.
   ```powershell
   python .claude/skills/rough-cut/rough_cut.py analyze "input" "output/rough-cut-analysis.json" --noise-db -35 --min-silence 0.45
   ```

## Tự duyệt timecode

1. Rà từng clip theo thứ tự. Đối chiếu khoảng lặng với transcript có timecode, audio hoặc khung hình trích từ footage khi có thể kiểm tra. Khoảng lặng có thể là cảnh minh họa hoặc nhịp lấy hơi. Khi thiếu căn cứ để cắt, giữ đoạn và ghi rõ lý do. Với clip không có tiếng, giữ các cảnh hình ảnh có ích.
2. Lập `output/rough-cut-plan.md` và `output/rough-cut-kept.json`. Đối chiếu điểm vào/ra với thời lượng nguồn, kiểm tra câu thoại, hook, thao tác kỹ thuật và vị trí crop. Giữ thứ tự clip trong báo cáo và thứ tự thời gian bên trong từng clip. Ghi kết luận duyệt và lý do giữ hoặc bỏ ở trường `review` của từng clip. Dùng `keep: []` khi đã xác định cả clip cần bỏ và ghi rõ lý do. Tự duyệt và tiếp tục trong cùng lượt, trừ khi người dùng yêu cầu chỉ lập bản cắt, yêu cầu duyệt tay, hoặc có lỗi thiếu nguồn hay không đọc được.
3. Ghi các đoạn **giữ lại** bằng giây từ đầu từng file. Mỗi đoạn cần ít nhất một frame ở 30 fps. `crop_x` và `crop_y` từ 0 đến 1, mặc định 0.5. Khi đổi khung, xem lại mặt MC, thân xe hoặc chi tiết đang minh họa. Chỉnh `crop_x` nếu cần dịch vùng crop sang trái hoặc phải và `crop_y` nếu cần dịch lên hoặc xuống.
   ```json
   {
     "clips": [
       {"source":"clip2.mp4","review":"Giữ trọn câu hook và thao tác.","keep":[{"start":0.2,"end":5.8}]},
       {"source":"clip10.mp4","review":"Giữ cảnh minh họa và đặt crop lệch phải.","keep":[{"start":0,"end":4.2,"crop_x":0.7}]}
     ]
   }
   ```
4. Kiểm tra kế hoạch bằng lệnh dưới đây. Sửa lỗi trước khi render. Với một file, dùng cùng lệnh với đường dẫn file nguồn. Script cũng chấp nhận JSON cũ có `keep` ở cấp gốc khi chạy với một file.
   ```powershell
   python .claude/skills/rough-cut/rough_cut.py validate "input" --cuts "output/rough-cut-kept.json"
   ```

## Render và kiểm tra

1. Sau khi tự duyệt và lệnh validate thành công, chạy render theo khung đã chọn. Khi dùng hai JSON, chạy validate cho từng JSON trước khi render. Giữ footage và bản xuất trên PC.
   ```powershell
   python .claude/skills/rough-cut/rough_cut.py render "input" "output/rough-cut-9x16.mp4" --aspect "9:16" --cuts "output/rough-cut-kept.json"
   python .claude/skills/rough-cut/rough_cut.py render "input" "output/rough-cut-16x9.mp4" --aspect "16:9" --cuts "output/rough-cut-kept.json"
   ```
2. Kiểm tra MP4 có H.264, đúng kích thước đã chọn, 30 fps, thời lượng phù hợp với tổng các đoạn giữ và track tiếng nếu có đoạn nguồn có tiếng. Kiểm tra điểm nối và bố cục tại các timecode đã đánh dấu nếu có thể xem frame hoặc nghe audio. Trả đường dẫn từng MP4, bản cắt và những chỗ cần người dùng xem lại.
