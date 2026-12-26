---
name: color-grading
description: "Chỉnh màu linh hoạt theo từng source, cảnh và mục đích clip. Dùng khi dựng clip cần xử lý màu, grade màu, cân màu giữa các cảnh, làm đẹp footage, chọn tông tự nhiên hoặc cinematic, chỉnh theo mẫu hay giữ màu sản phẩm."
---

# Chọn màu theo nội dung và ánh sáng thực tế

Mục tiêu là hình dễ xem, đúng chủ thể và liền mạch khi cắt. Có thể giữ nguyên, chỉ cân kỹ thuật, chỉnh riêng vùng hoặc thêm phong cách. Không mặc định cinematic, tối, cam xanh, một preset theo tên thương hiệu hay một mức đậm chung cho cả clip. Nếu anh giao tự chọn, tự so sánh và quyết định, chỉ hỏi khi thiếu dữ kiện quan trọng.

## Trước khi chỉnh

1. Đọc brief, nội dung thoại, mẫu được chỉ định và phản hồi anh đã duyệt. Ưu tiên yêu cầu lần này. Nếu anh giữ màu gốc hoặc tự chỉnh, bỏ qua áp màu và dùng nguồn gốc. Không mã hoá lại chỉ để giữ nguyên.
2. Đọc timeline đã chọn. Tách theo điểm cắt và khi thay đổi ánh sáng, máy, profile hoặc vai trò cảnh. Ghi file, in/out, mục đích và vật cần giữ đúng màu. Một file có thể chứa nhiều cảnh. Nếu chưa có timeline, xem các đoạn đại diện rồi chia trước khi xử lý.
3. Xác định profile từ metadata và thông tin quay. Chỉ chuyển Log khi biết đúng profile và gamut. Không đoán Log vì ảnh nhạt, không chuyển hai lần. Với HDR chưa có quy trình chuyển phù hợp, báo rõ và không áp preset SDR.
4. Khóa cảnh bằng chứng như vệt sáng, cos/pha, nhiệt màu, màu thật của phim kính và đối chứng trước/sau. Giữ nguồn, không tự cân trắng, khớp màu hoặc thêm look. Nếu cần chuyển kỹ thuật có căn cứ, giữ cùng chuẩn hiển thị cho cả cặp. Không làm sáng đèn để phóng đại hiệu quả.

## Quyết định riêng từng cảnh

- Chọn một cảnh chuẩn cho mỗi nhóm cùng điều kiện ánh sáng. Xem đầu, giữa, cuối và điểm đổi sáng ở đúng khoảng dùng. So da MC, sơn xe, vùng tối, kính, chi tiết phản chiếu và logo. Chỉ cân trắng khi có căn cứ. Bảo toàn ánh sáng có chủ ý như đèn vàng xưởng, trời chiều hay đường đêm.
- Nếu hình đã đạt, giữ gốc. Nếu chỉ lệch sáng hoặc ám màu, dùng color-correction. Nếu lệch giữa máy, dùng color-match cho các cảnh tương đồng đã chuẩn hóa. Dùng skin-tone hoặc color-mask khi chỉ một vùng có vấn đề. Không kéo cả hình vì một vùng nhỏ.
- Ví dụ MC ngoài trời cần da tự nhiên, cảnh thi công trong xưởng cần thấy mép phim và thao tác, cận sơn cần đúng sắc và phản xạ. Teaser có thể tăng tương phản nếu vẫn thấy chi tiết. Đây là tiêu chí đánh giá, không gán preset theo loại cảnh.
- So bản gốc, bản cân kỹ thuật và tối đa hai lựa chọn có lý do trên cùng khung hình. Có thể dùng thông số riêng thay preset. Chỉ thêm phong cách khi giúp truyền tải đúng ý và tốt hơn bản cân kỹ thuật. Khi ngang nhau, chọn bản ít can thiệp hơn. Giảm hoặc bỏ look nếu da cam, trắng ám xanh, đỏ logo sai, sơn đổi sắc, đen bệt hay mất chi tiết sáng.
- Dùng công thức ổn định trong cùng điều kiện, tránh cân tự động từng frame gây nhấp nháy. Nếu ánh sáng chuyển liên tục, nội suy nhẹ trong công cụ dựng hoặc chọn mức dung hòa. Xem các mối nối theo thứ tự phát, đặc biệt khi quay lại MC sau B-roll. Thống nhất cảm giác giữa các góc cùng bối cảnh, giữ khác biệt ngày và đêm.

## Công cụ

Chạy trong thư mục skill. Dùng Python của OpenMontage/.venv trong repo nếu có, hoặc E:/ClipAi_venv/Scripts/python.exe trên máy anh. Cần numpy, OpenCV, Pillow, FFmpeg và FFprobe. Dùng đường dẫn tuyệt đối và tiền tố đầu ra riêng cho từng cảnh trong thư mục dự án. Không ghi đè nguồn.

```bash
<python> scripts/chinh_mau.py ds
<python> scripts/chinh_mau.py soat "<đoạn>" --ra "<gốc>_kiem"
<python> scripts/chinh_mau.py soat "<đoạn>" --truoc "<can.json>" --chi thi_cong_sach,sang_trong --dam .25 --ra "<gốc>_thu"
<python> scripts/chinh_mau.py chinh "<đoạn>" --truoc "<can.json>" --ra "<gốc>_nen"
<python> scripts/chinh_mau.py chinh "<đoạn>" --them '{"tuong_phan":1.04,"bao_hoa":0.98}' --dam 1 --ra "<gốc>_rieng"
```

- soat lấy 10%, 50%, 90% của đoạn, hoặc một mốc với --luc <giây>. Mở ảnh _soat.jpg và đọc _do.json. Các phân vị độ sáng và tỷ lệ gần đen/trắng chỉ gợi ý vùng cần xem, không phải mục tiêu bắt buộc. Cột TỰ NHIÊN là nền sau --truoc, giống gốc nếu chưa truyền công thức. Dùng xem để xem toàn bộ lựa chọn.
- chinh mặc định tu_nhien, không phủ màu. --look <tên> chỉ khi đã chọn. --dam từ 0 đến 1 điều chỉnh phần sáng tạo, mặc định .35 khi thêm look hoặc thông số riêng. --dam 0 giữ nguyên bước --truoc. --luc chỉ đặt mốc xem, **--xuat xử lý toàn file**. Với nhiều cảnh trong một file, chỉ áp JSON đúng khoảng trên timeline hoặc xuất từ đoạn đã tách. Không dùng một LUT cho toàn bộ nguồn hỗn hợp.
- Ghi quyết định vào mau-tung-canh.md ở dự án gồm khoảng nguồn, lý do, công thức và điểm cần kiểm tra. Chỉ lưu sở thích dùng lại khi anh xác nhận, kèm điều kiện áp dụng và ngoại lệ. Không biến góp ý cho một clip thành luật chung.
- Không grain, không phủ bụi/khói lên cận lens. Chồng chữ, logo và đồ họa sau chỉnh màu. Chạy color-qc, mở ảnh soát và xem nháp trước khi gửi. Gửi nháp → anh duyệt → mới đưa vào CapCut. Không tự áp màu vào project CapCut.

## Nhiều cảnh, mỗi cảnh một công thức (26/12/2026)

```bash
<python> scripts/tung_canh.py can  canh.json --ra <thư mục dự án>    # tự gỡ ám + cân da → canh_can.json, dùng file này cho 2 lệnh dưới
<python> scripts/tung_canh.py xem  canh.json --ra <thư mục dự án>    # bang_goc_moi.jpg, mở ra xem và sửa trước
<python> scripts/tung_canh.py xuat canh.json --ra <thư mục dự án>    # moi.mp4 (không tiếng), so_sanh.mp4, công thức + LUT từng cảnh
```
```json
{"goc":"D:/Clip/input","fps":50,"khung":[1920,1080],"mem":0.2,"canh":[
 {"file":"C001.MP4","tu":3.3,"den":5.3,"look":"trong_tuoi","dam":1,"them":{"ev":0.45},"mau":{"128":{"xoay":3,"bao_hoa":1.6}}}]}
```
- `them` ghi đè khoá công thức, `mau` sửa đúng dải màu theo hue, `mem` 0 đến .24 là lớp sáng mềm (0 cho cảnh bằng chứng). LUT .cube không mang được lớp sáng mềm.
- **Luôn chạy `can` sau khi đặt look** (anh chê bản đầu ám xanh, da chưa cân, 26/12/2026): look nhuộm lạnh cộng dồn lên ám sẵn có của xưởng. `can` đo vùng xám, trắng, tối riêng rồi kéo về trung tính, chỉ chừa chút lạnh ở bóng tối; đưa da về 122 đến 125° và khoảng sáng chung, không đổi nước da. Vẫn phải soi cận mặt gốc | mới.
- `"can"` từng cảnh: mặc định .85; kính ướt, trời phản chiếu .45 đến .6 (kéo hết thì xe trắng ngả hồng). Cảnh bằng chứng đặt `"khoa": true` để bỏ qua bước cân, và không đặt look.
- Chất cinematic nằm ở tương phản, vùng sáng mềm và tách màu, không nằm ở phủ xanh.
- **Phơi sáng từng cảnh trước, màu sau**: mặt người khoảng .5 đến .6 thì look mới lên đúng. Mặt tối .32 mà chỉ phủ look sẽ ra xám.
- **Nổi màu bằng tách từng dải** (lá, da, xanh dương, ám tím, trắng ngà), không kéo tối cả hình. Đặt `sat_max` để không đổi màu dụng cụ: gạt phim vàng chanh từng bị thành xanh neon vì dùng chung dải với lá.
- Cận kính ướt, phim xanh: bỏ `tach_tong` và giảm dải hue 205 kẻo cả hình ám xanh lơ. Cảnh thành phẩm giữ đúng độ tối phim.
- Look `trong_tuoi` học từ phần ban ngày của một phim ngắn, thử trên 15 cảnh. Anh khen đúng chất cinematic, đã giảm xanh và cân da theo góp ý, **bản giảm xanh chờ anh duyệt**: chưa dùng làm mặc định.
