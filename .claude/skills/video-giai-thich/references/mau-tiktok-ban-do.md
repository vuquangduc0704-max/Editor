# Học 3 mẫu TikTok bản đồ (anh gửi 10/12/2026)

Công cụ: `scripts/phong_cach_ban_do.py` (bổ sung, không thay các kiểu A–D đã có). Clip mẫu lưu ở `D:\BigBoss AI\Mau_TikTok_ban_do\` (không đưa lên repo).

| Kiểu | Kênh mẫu | Nội dung | Dài | Nhận diện |
|---|---|---|---|---|
| E | @saigontrenbando — "Xa lộ Hà Nội" | lịch sử một con đường | 41 s | vệ tinh tối khử màu, tuyến VÀNG dày, tiêu đề 2 tầng vàng ánh kim |
| F | @vonam.bds — "Eco Green Q7, 3 tin vui" | BĐS + quy hoạch quanh dự án | 112 s | vệ tinh tối, viền vùng NEON phát sáng, mỗi tuyến một màu neon, checklist |
| G | @fujihome_com — "Quận 9 thuê trọ cụm nào" | so sánh khu vực, mật độ, đi lại | 206 s | bản đồ XÁM NHẠT tối giản, tiêu đề đen trái trên, phụ đề trắng viền đen |

## E — "Sài Gòn trên bản đồ" (lịch sử / địa danh)
- **Nền**: vệ tinh Sentinel tối + khử màu (~55 %), dải tối phía trên cho tiêu đề; đường phố trắng mảnh hiện khi cần "toàn mạng lưới".
- **Tiêu đề 2 tầng** giữa trên: dòng nhỏ trắng (mốc thời gian/ngữ cảnh: "KHỞI CÔNG 1957", "NĂM 1984 ĐỔI TÊN") + dòng to vàng ánh kim gradient có glow ("XA LỘ BIÊN HÒA"). Đổi tên → tên cũ hiện mờ phía sau, tên mới đè lên; gạch đỏ ngang tên cũ.
- **Tuyến**: vàng dày ~10 px vẽ dần từ đầu → cuối, có chấm vòng ở điểm cuối; đổi tên đường → đổi màu tuyến (vàng → xanh nhạt).
- **Nhãn**: viên thuốc nền tối viền trắng mảnh, chữ in hoa đậm ("BIÊN HÒA", "XA LỘ BIÊN HÒA").
- **Ảnh tư liệu**: ô nhỏ (~1/3 rộng) viền trắng, chú thích nghiêng "Xa lộ Hà Nội (2010)" + nguồn ngay dưới; ảnh AI ghi rõ "ảnh minh hoạ AI".
- **Icon minh hoạ**: máy bay trắng bay dọc tuyến (lời đồn "đường băng"), mũi tên nhỏ chạy dọc tuyến (sáng đi – chiều về).
- **Logo kênh** tròn góc trên trái; nguồn dữ liệu chữ nhỏ trên nền; kết: câu hỏi vàng + chip "Bình luận nhé 👇".
- Nhịp: 1 tiêu đề / 4–6 s, mỗi ý = 1 thay đổi bản đồ; không phụ đề chạy (tiêu đề chính là chữ).

## F — "Võ Nam" (BĐS, quy hoạch)
- **Nền**: vệ tinh Google Earth tối nhẹ; camera zoom/pan mượt giữa các điểm.
- **Vùng dự án**: viền NEON xanh lá dày + glow 2 lớp + phủ xanh nhẹ; số to neon ở giữa ("14,01 HA", "≈ 20 SÂN BÓNG").
- **Mỗi hạng mục một màu neon**: đường vàng, metro cyan, cầu cam, đi bộ hồng; tuyến vẽ dần, đầu tuyến có chấm sáng; "đã có thông báo thu hồi" → tuyến chuyển đỏ.
- **Chip vàng** nhỏ "TẬP 9", "TIN VUI 1/3" trên tiêu đề; tiêu đề trắng/neon in hoa giữa trên; số khoảng cách to ("~300 M", "13 PHÚT").
- **Checklist**: thẻ đen viền xanh neon, ô tick xanh hiện lần lượt, ô trống = chưa xong; nền bản đồ MỜ + TỐI khi thẻ hiện.
- **Timeline** ngang có chấm màu theo hạng mục (07/26 – Q4/28 – 12/29); thẻ tổng kết "3 tin vui · còn vài năm".
- Ảnh phối cảnh dự án trong khung bo góc + chú thích nguồn (Sở Xây dựng, Sun Group…); meme mặt người chen 1–2 lần cho vui.
- Kết: thẻ avatar hoạt hình + "Liên hệ" + câu hỏi tương tác.

## G — "Fujihome" (so sánh khu vực, dài)
- **Nền**: bản đồ xám nhạt tối giản (OpenFreeMap / OSM), sông xám đậm hơn; ranh giới khu vực ĐEN DÀY; vùng tô pastel (vàng/xanh/tím) hoặc heatmap mật độ ô vuông (WorldPop).
- **Đầu khung trái trên**: chip đen nhỏ "• BẢN ĐỒ · QUẬN 9" + tiêu đề đen rất đậm ("Mật độ dân cư", "Ra cao tốc, vào Quận 1"); logo kênh phải trên.
- **Phụ đề**: chữ trắng rất đậm VIỀN ĐEN DÀY, từ khoá/số VÀNG, giữa khung ~y 1330, 1 dòng.
- **Hộp chú thích** trắng dưới khung (vạch vàng trên mép), các dòng icon + chữ tích luỹ dần theo lời.
- Khoanh vùng: vòng nét đứt (tím/cam), vòng tròn đỏ có nhãn đỏ "1 · Vinhomes Grand Park", dấu X đỏ loại trừ.
- **Đi lại**: đồng hồ "6:52 Thứ Hai" chạy, chú giải màu theo phương tiện, mỗi phương tiện một tuyến màu chạy song song, biển cảnh báo kẹt xe đỏ; kết bằng biểu đồ thanh thời gian.
- Icon 3D nhỏ (mũ tốt nghiệp, toà nhà), ảnh thật trong khung có nhãn vàng ("SUỐI TIÊN").
- Kết: thẻ tối "Follow để xem tiếp" + chip các quận khác.

## Điểm chung (luật áp dụng cho clip bản đồ sau)
1. **Một ý = một thay đổi trên bản đồ** (vẽ tuyến, tô vùng, ghim, zoom) — không để bản đồ đứng yên quá 3 s.
2. **Tiêu đề đoạn luôn hiện** ở đầu khung (đổi theo ý), chữ in đậm, 1–2 dòng; phụ đề tách riêng ở giữa/dưới.
3. **Mã màu nhất quán** theo hạng mục, chú giải ngắn khi có ≥ 3 màu.
4. **Số liệu to, đặt ngay trên bản đồ** (diện tích, khoảng cách, phút) — không giấu trong phụ đề.
5. **Ảnh thật nhỏ, có năm + nguồn**; ảnh AI phải ghi "ảnh minh hoạ AI".
6. **Nguồn dữ liệu bản đồ** chữ nhỏ trên khung (OSM, Esri/Maxar, Sentinel, WorldPop…).
7. Kết bằng **câu hỏi tương tác** + lời mời bình luận/follow.

## Chọn kiểu
- Lịch sử, địa danh, "bạn có biết" → **E**.
- Dự án, quy hoạch, tin tức hạ tầng (nhiều hạng mục, tiến độ) → **F**.
- So sánh khu vực, hướng dẫn chọn chỗ ở/đi lại, clip dài → **G**.
- Kể chuyện đời thường một khu (như "Một buổi chiều ở Thủ Đức") → kiểu bản đồ ứng dụng 2D + 3D (`ban_do_duong.py`, ví dụ `d_vector_2d_thu_duc/dung_thuduc_v3.py`), mượn thêm chip/tiêu đề của E–G khi hợp.
