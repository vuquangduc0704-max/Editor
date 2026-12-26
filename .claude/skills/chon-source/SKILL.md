---
name: chon-source
description: "Tuyển đoạn quay đúng từng ý thoại, so sánh thẩm mỹ, loại cảnh lặp và rà B-roll trong bản dựng. Dùng khi chọn source, đổi cảnh, dựng review hoặc teaser từ footage thật."
---

# Tuyển cảnh theo nội dung và thẩm mỹ

Nhận thư mục, brief và bản thoại có timecode nếu có. Làm trọn bước tuyển và tự soát, sau đó tiếp tục quy trình dựng đang chạy. Nếu chỉ yêu cầu tuyển, trả danh sách chọn và phương án dự phòng. Không sửa source. Giữ riêng dữ liệu từng dự án trong projects/<tên>/work/selects/<phiên bản>/<khung>/ dưới gốc Editor. Không đưa footage, bảng ảnh hoặc thông tin khách hàng lên Git.

## Đọc nội dung trước khi chọn

1. Đọc brief, phản hồi đã duyệt và transcript đã sửa theo timeline sau cắt. Tách mỗi ý cần hình thành một khoảng thời gian. Ghi rõ đối tượng, đúng phiên bản, vị trí, hành động, trạng thái trước/sau và khoảnh khắc cần thấy. Nếu chỉ có nhạc, bám shot list và diễn tiến sản phẩm. Giữ MC khi biểu cảm hoặc lời khẳng định có giá trị.
2. Kiểm kê toàn bộ nguồn liên quan, gồm thư mục con được giao. Xem ảnh tổng quan bằng công cụ sẵn có hoặc FFmpeg (lấy 1–2 ảnh/giây, chia trang, tăng tần suất cho thao tác nhanh). Đọc ảnh thật từng trang. Ghi file, khoảng giây, cỡ cảnh, chuyển động, chi tiết nhìn thấy và lỗi. Tên file chỉ để tra cứu. Đối chiếu nhãn sản phẩm, xe và bối cảnh. Không suy mã phim, công suất hoặc nhiệt màu chỉ từ hình.
3. Với mỗi ý, tìm 2–3 đoạn khác nhau nếu có, kể cả đoạn đẹp ở giữa take dài. So sánh cả các take quay lại. Không chế thêm ứng viên khi thiếu nguồn. Dành cảnh đặc trưng nhất cho đúng câu cần chứng minh. Đặt điểm hành động trùng từ khóa, cho thấy lúc bắt đầu và kết quả, bỏ đoạn dò nét, hạ máy, tay che, lia hụt.
4. Ví dụ câu “kỹ thuật viên gạt nước dưới phim kính lái” cần nhìn rõ mép gạt, nước dịch chuyển và đúng kính. Toàn xe bóng đẹp chỉ hợp giới thiệu hoặc kết. Với so sánh cos/pha, ưu tiên cùng góc, cùng mặt đường và phơi sáng tương đương. Không tráo trước/sau. Với PPF, cảnh bóc lớp bảo vệ khác cảnh tháo phim cũ.

## So sánh đoạn thực

Dùng Python 3.10+, ffmpeg và ffprobe. Trong thư mục làm việc mới của từng khung tạo plan.json UTF-8. at và length tính bằng giây trên timeline, start/end là giây trong nguồn gốc, x/y là vị trí crop 0–1. Chọn khoảng vừa đủ length và xếp các ý không chồng lấn trên cùng track. Ví dụ cấu trúc sau khi đã xem:

```json
{"aspect":"9:16","beats":[{"at":8.2,"length":2,"line":"Gạt nước dưới phim kính lái","options":[
 {"file":"C:/Footage/C001.mp4","start":4.2,"end":6.2,"x":0.6,"match":true,"scores":[5,4,4,5,4],"why":"Thấy lưỡi gạt đẩy nước ra mép kính, không che tay."},
 {"file":"C:/Footage/C002.mp4","start":1,"end":3,"match":false,"why":"Đang vệ sinh kính trước khi dán."}
]}]}
```

Dùng đường dẫn tuyệt đối tới selects.py nằm cạnh chính tệp SKILL.md này. Khi đọc thủ công từ lệnh dựng khác, thay biến bên dưới bằng thư mục thực chứa tệp này. Thay PLAN bằng đường dẫn thực đến plan.json và dùng thư mục dự án đang làm cho đầu ra.

```
python "${CLAUDE_SKILL_DIR}/selects.py" preview "PLAN"
python "${CLAUDE_SKILL_DIR}/selects.py" rank "PLAN"
```

- Chạy preview trước, mở từng ảnh review theo ID mà lệnh in ra. Xem 5 mốc theo đúng khung đích. Khi hành động nhanh, có chuyển nét hoặc nghi rung, trích thêm chuỗi 8–12 ảnh/giây và xem ở độ phân giải đủ lớn. Nếu không xem được, ghi thiếu kiểm chứng, không tự chấm. Thay nguồn, timecode hoặc crop phải xem lại.
- Sau khi xem mới điền match, why và scores. Sai hoặc chưa xác minh đúng đối tượng, sai thao tác, cắt mất chi tiết quan trọng, rung nặng, lỗi nét hoặc ngược trình tự thì match=false. Ghi lý do bằng chứng nhìn thấy, tránh nhận xét chung chung. Không dùng điểm đẹp để bù sai nội dung.
- Chấm 0–5 theo thứ tự **độ rõ của bằng chứng (40%), bố cục và nền (20%), chuyển động và điểm cắt (15%), nét và ánh sáng (15%), độ nối với cảnh bên cạnh (10%)**. 5 là nổi bật, 3 là đủ dùng, dưới 3 ở bốn mục đầu bị loại. Xem hướng nhìn, trục xe, cỡ cảnh, khoảng trống cho chữ, da MC và màu sơn. Không lặp cùng góc chỉ vì file khác.
- Chạy rank rồi đọc plan.picks.json. Script tổng hợp đánh giá của người xem, kiểm thời lượng và tránh lặp khoảng nguồn đã chọn. Nếu pick rỗng, tìm thêm take, điều chỉnh nhịp hoặc giữ MC, dùng ảnh đúng sản phẩm hay thẻ thông tin có căn cứ nếu cần che mối cắt. Không lấp chỗ trống bằng cảnh sai. Nếu một cảnh cần cho ý sau hơn, đổi ứng viên ở ý trước rồi xếp lại.
- Chuyển lựa chọn vào covers hoặc timeline thực tế của công cụ dựng. Với rough-cut giữ đúng thứ tự tên và thời gian, chỉ dùng lựa chọn để quyết định keep và crop. Phân biệt thời gian nguồn và thời gian bản dựng. Giữ nguyên thoại, che biển số theo quy trình. Không dùng trực tiếp JSON này làm file render.

## Điều người dùng đã chốt qua các clip (12/2026)

- Lời MC khác kịch bản thì hình và chữ theo LỜI MC. Cảnh nói về chính chiếc xe phải đúng đời xe, soi màn hình, vô lăng, màu ghế.
- Lái xe chọn cảnh tốc độ thật, không timelapse. Ý "quan sát ban đêm" dùng góc trong xe nhìn qua kính lái. Lời nhắc người nhận xe ưu tiên khoảnh khắc trao hoa, bàn giao.
- Các cảnh sản phẩm liền nhau lấy cùng một bộ quay (cùng nền, ánh sáng), ưu tiên một cảnh dài liền. Không để hai cảnh liền nhau cùng góc. Thẻ thông số đặt trên cảnh thấy trọn hộp và sản phẩm.
- Trước khi báo thiếu nguồn hoặc thiếu voice, liệt kê lại thư mục gốc và so từng tên file với bản đã chép. Không tự thay bằng giọng AI khi chưa hỏi.
- Cắt lời: nghe hết âm tiết cuối, nhất là sau số có đơn vị (%, W, K). Câu kêu gọi cuối clip giữ trọn lời MC.

## Tự duyệt và học từ phản hồi

Xem bản nháp quanh từng mối nối, trước và sau khoảng nửa giây cùng thời điểm từ khóa. Xem lại lần nữa không tiếng để phát hiện cảnh lặp, sai hướng, nhảy thao tác, vùng bị chữ che. Kiểm tra cả hai tỉ lệ nếu được giao. Tự thay cảnh yếu bằng phương án kế tiếp và kiểm tra lại. Báo ngắn các ý thiếu hình và timecode cần người dùng quyết định. Giữ bước duyệt trước khi đưa vào CapCut.

Khi người dùng thay cảnh, ghi timecode, lựa chọn cũ/mới, lý do đã xác nhận và phạm vi áp dụng vào projects/<tên>/work/selects/feedback.md. Chỉ ghi sở thích dùng lâu dài vào projects/selection-preferences.md khi người dùng xác nhận dùng cho các clip sau. Đọc cả hai nếu có mỗi lần tuyển, lọc theo thương hiệu và loại clip. Không suy ra quy tắc chung từ một lần đổi. Các ghi chú này ở máy hiện tại.
