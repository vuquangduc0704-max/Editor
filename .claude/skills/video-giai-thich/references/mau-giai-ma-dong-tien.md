# Kiểu H — "Giải mã dòng tiền" (mẫu Facebook Reels, học 11/12/2026)

Mẫu: Reels của trang "Trà Đá Biz", đồ hoạ ký tên `mag.studio`: "VinFast bán nhà máy, rồi làm xe cho Mỹ". 9:16, 1080×1920, 30 fps, dài 3:52.
Có 65 câu, trung bình ~3,6 s một câu, và **hình đổi mỗi 2–4 s**. Bản tải về để học: `D:\BigBoss AI\Mau_Facebook` (chỉ dùng để học, không dùng lại hình của họ).
Lớp đồ hoạ dựng lại phong cách: `scripts/phong_cach_giai_ma.py`. Ảnh thử các lớp: `examples/h_giai_ma/thu_h.py`.

## 1. Cấu trúc kịch bản (thứ đáng học nhất)

| Đoạn | Thời gian | Việc | Câu mẫu |
|---|---|---|---|
| Móc nghịch lý | 0–17 s | 3 sự kiện có vẻ trái nhau trong cùng một tuần | "Một tay bán, một tay mua trong cùng một tuần… nhưng cả ba việc nối với nhau bằng một sợi dây." |
| Câu hỏi lõi | 17–19 s | Một câu hỏi ngắn, đóng khung cả clip | "Ai đang giữ khoản nợ?" |
| Kể theo mốc thời gian | 19–150 s | Mỗi chương mở bằng kicker "THÁNG 5/2026 · CHUYỂN NHƯỢNG" | Dùng số liệu cụ thể có "khoảng / ~" |
| Ẩn dụ đời thường | rải khắp | Biến số khô thành hình dễ hiểu | "Cứ 1 đồng giá bán có gần 14 đồng nợ" · "bán căn nhà đang gánh nợ rồi thuê lại để ở" · "cứ 100 chỗ, 67 chỗ có xe" |
| So sánh tiền lệ | 70–150 s | Lấy công ty khác cùng mô hình | Magna Steyr (Áo), Thaco Chu Lai lắp Mazda, Fisker hết tiền thì dây chuyền dừng |
| Lật lại | 151–213 s | Số liệu sổ sách rồi giải nghịch lý | "Vì vậy, bán và mua không đi ngược nhau. Nợ cũ đi theo nhà máy, nợ mới ở lại với hãng." |
| Trao công cụ | 213–224 s | "Nếu bạn muốn tự theo dõi, hãy nhìn 3 thứ" + checklist ①②③ | |
| CTA + vòng lặp | 225–232 s | Kêu gọi theo dõi, rồi câu chốt lặp lại câu mở | "Một tay bán, một tay mua — và thứ thật sự đổi chỗ là khoản nợ." |

**Luật viết lời:**
- Câu ngắn 8–15 chữ.
- Mỗi con số đi kèm một phép so sánh, ví dụ "gấp ~7 lần tiền mặt" hay "cứ 100 đồng… bằng ~5 đồng".
- Không nêu ý kiến. Chỉ xếp sự kiện để người xem tự thấy.

## 2. Bố cục khung

- **Vùng an toàn:**
  - ~280 px trên cùng để trống cho giao diện Reels/TikTok.
  - Tên kênh nhỏ ở y≈284.
  - Kicker y≈330, tiêu đề từ y≈372, lề trái ~104 px.
  - Nội dung đồ hoạ nằm trong y 560–1500. Dòng nguồn ảnh chữ in hoa rất nhỏ ở y≈1530.
  - Phía dưới để trống cho chú thích và nút của nền tảng.
- **Nền:** b-roll thật tối ~30 %, hơi mờ, bớt màu (nhà máy về đêm, dây chuyền, xe, nội thất xe). Không có khung nào nền đen trơn.
  - Một b-roll giữ suốt cả chương, đồ hoạ đổi trên nền đó.
- **Tiêu đề:** serif đen rất đậm (dựng lại bằng Noto Serif Black), 2 dòng, căn trái, cỡ ~74 px.
  - Từ khoá màu cam (255,106,26) **có gạch chân**.
  - Chữ hiện từng từ; lúc chuyển chương các ký tự bay tán ra rồi tụ lại (glitch).
- **Kicker:** chữ in hoa nhỏ màu cam, giãn chữ, dạng "MỐC · CHỦ ĐỀ", gõ ra từng ký tự. Mỗi chương đổi kicker.
- **Không có phụ đề chạy theo lời.** Tiêu đề và đồ hoạ đã mang ý chính.

## 3. Bộ đồ hoạ (→ hàm trong `phong_cach_giai_ma.py`)

| Mẫu dùng | Hình | Hàm |
|---|---|---|
| Mở đầu: ảnh lễ ra xe, sự kiện thật | thẻ ảnh viền trắng bo góc + ô logo trắng + chip cam "XE TỰ LÁI CẤP 4" | `the_anh`, `bat_the`, `o_logo`, `Chip` |
| "Một tay bán, một tay mua" | 2 thẻ ảnh + **con dấu** BÁN đỏ / MUA xanh nghiêng đập xuống; dây cong nối 2 thẻ + nhãn đỏ "NỢ?" | `ConDau` |
| "~182.000 tỷ" | số serif cam to **đếm lên** + mô tả serif trắng + dòng phụ in hoa xám, từ khoá cam | `SoDem` |
| "1 đồng ↔ 14 đồng nợ" | hai **chồng xu** (vàng 1 đồng, đỏ 14 đồng) chồng dần | `ChongXu` |
| Mốc cũ cần nhắc lại | **thẻ số tối** "05/2026 · ~13.310 tỷ" ghim lên dòng thời gian | `TheSoToi` |
| Bán rồi thuê lại | sơ đồ **nhà nét trắng 3 phòng**, phòng tô cam "VINFAST Ở", "CHO THUÊ" | `so_do_nha` |
| "100 chỗ, 67 có xe" | **lưới 10×10 ô**, ô cam có biểu tượng xe, còn lại ô trống viền xám | `LuoiO` |
| Nợ cũ ↔ nợ mới, lỗ ↔ tiền mặt | **cột đỏ ↔ cột cyan/xám**, số trên đỉnh đếm theo | `CotSoSanh` |
| Khách mạnh/yếu, xây ↔ mua lại | **thanh tiến độ** xanh/đỏ/cam/xám có nhãn | `thanh_tien_do` |
| Hiệu chuẩn cảm biến | xe nhìn từ trên + làn nét đứt + vùng quét camera (cyan) / radar (cam) / lidar (vòng xanh nét đứt) | `xe_cam_bien` |
| Bản đồ thế giới → thành phố | vệ tinh Esri, ranh giới cyan phát sáng, **ghim đỏ** + nhãn đen, **cung bay** cam/cyan có đầu sáng, thẻ lịch trình viền màu, chip gạch "kế hoạch cũ" | `bando` + `ghim`, `cung_bay`, `TheLichTrinh`, `Chip(gach=True)` |
| Xương sống | **dòng thời gian ngang**: các thẻ số đã nói được ghim lên trục; chuyển chương = máy lùi ra thấy trục rồi lướt tới mốc mới; **vạch đỏ dọc** đánh dấu "đang ở đây" | `DongThoiGian`, `vach_do` |
| Trao công cụ | thu toàn trục nhỏ lại + **checklist số tròn** ①②③ hiện theo lời | `CheckSoTron` |
| CTA | "THEO DÕI KÊNH / ĐỂ XEM TIẾP" + thẻ kênh + con trỏ bấm "Theo dõi" + chuông lắc | `cta_kenh` |
| Chuyển cảnh | hai cảnh cùng nhoè mạnh rồi nét lại (0,4–0,6 s); tiêu đề cũ mờ đi trước | `chuyen_mo` |

## 4. Nhịp và chuyển động

- Mỗi câu có **ít nhất một thay đổi hình**: thêm thẻ, đổi số, thêm chip, hoặc đóng dấu.
  - Ví dụ chồng thẻ: ảnh → thêm logo → thêm chip → thêm thẻ thứ 2.
- Số liệu luôn **đếm lên** khi giọng đọc tới con số. Biểu đồ mọc trong 0,8–1,2 s.
- Bản đồ zoom liên tục từ thế giới xuống thành phố rồi xuống nhà máy. Ghim rơi xuống, rồi nhãn và thẻ ảnh hiện sau.
- Mở chương bằng câu hỏi ("Ai mua?", "Còn VinFast thì sao?"), sau đó trả lời bằng hình.
- **Kết lặp lại hình mở đầu** (2 thẻ BÁN/MUA), thêm chữ "khoản nợ" và dấu NỢ. Nhờ vậy clip xem vòng lại liền mạch.

## 5. Áp dụng cho kênh của anh

- Hợp với chủ đề kinh doanh, doanh nghiệp, thị trường ô tô, phụ kiện, dự án: giải thích "vì sao", "tiền đi đâu".
- B-roll ưu tiên quay thật của xưởng, xe, sản phẩm. Ảnh mạng phải đúng sự kiện và thời điểm, ghi nguồn ở dòng chữ nhỏ.
- Số liệu phải tra từ nguồn chính thống, dùng "khoảng/~" khi làm tròn, ghi nguồn ở chân khung.
- Logo thương hiệu chỉ dùng để nhận diện (ô logo trắng), không làm biến dạng.
- Giọng AI kể đều, chậm vừa (+0 % đến +6 %). Nhạc nền nhẹ kiểu tin tức/lo-fi, đặt rất nhỏ dưới giọng; vẫn theo luật nhạc mỗi clip một bài mới.
