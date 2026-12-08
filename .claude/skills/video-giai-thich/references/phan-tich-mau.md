# Phân tích 3 clip mẫu (D:\BigBoss AI\Demo, 08/12/2026)

Cả 3 đều TikTok dọc 9:16 (576×1024 gốc; dựng lại ở 1080×1920), lời đọc dày, chữ hiện đúng nhịp lời.

## C — bản đồ số liệu (kênh BĐS, ~3:56)

- **Nền**: ảnh vệ tinh tối, khử màu ~70 %, ám xanh lạnh; nghiêng phối cảnh 3D ~35–50°; mở đầu mây trắng bay vào rồi tan.
- **Đối tượng**: vùng phường tô xanh viền sáng / khối vàng nổi 3D viền đứt; tuyến metro xanh neon phát sáng, vẽ dần;
  ghim tròn cam + nhãn chữ trắng nền navy.
- **Chữ**: tiêu đề 2 dòng giữa trên (dòng 1 trắng, dòng 2 vàng, in hoa đậm, có bóng); chip ngày viền vàng góc trái trên; tên kênh nhỏ góc phải trên;
  thẻ số navy trong suốt (nhãn nhỏ + số to đếm lên); biểu đồ cột (cột mọc dần, số đếm); thẻ trích báo nền trắng đầu đỏ; checklist;
  phụ đề karaoke trắng y≈1400/1920, từ khoá + số vàng; dòng nguồn rất nhỏ ở đáy.
- **Âm**: chỉ giọng đọc (có thể nhạc rất nhỏ).
- **Nhịp**: mỗi câu một chuyển động camera (bay/đổi góc), không cắt cứng.

## A — bản đồ + MC + flycam (kênh đô thị, ~3:20)

- **Nền**: vệ tinh màu tự nhiên, tối nhẹ; vùng tô màu đậm (đỏ/xanh lá/xanh dương) viền trắng; tuyến vẽ chạy dần nhiều màu.
- **Chữ**: tiêu đề có **số tròn** ①②③ màu cam + chữ cam in hoa, bên dưới hàng chỉ số (nhãn trắng nhỏ / giá trị cam to);
  thẻ chỉ số = icon trắng nền đen + giá trị trên nền **xanh chanh**; nhãn khối nền đen chữ trắng.
- **MC**: ngồi bàn nền đen, chiếm nửa dưới; phụ đề trái có **vạch vàng** đứng, từ khoá vàng. Xen flycam đô thị.

## B — hoạt hình 3D kể chuyện (kênh dạy làm video, ~0:38)

- **Hình**: 3D hoạt hình tông **xanh lá tối**, đèn treo hình nón chiếu xuống; linh vật đầu tròn tối viền sáng, mũ vàng, mắt/miệng phát sáng (biểu cảm đổi theo lời);
  vật thể chính trên **bệ tròn viền sáng**; cảnh minh hoạ (phố, núi hoàng hôn); ghép 3 cột "3 cách tiếp cận".
- **Chữ**: rất to, in hoa, trắng có bóng, giữa dưới (y≈1550), đổi theo từng cụm 1–2 từ, nảy nhẹ; chip nhãn nhỏ viền sáng phía trên ("HƯỚNG 1", "BẢN 2");
  tiêu đề màu (xanh chanh / vàng / đỏ / xanh dương) dưới chip.
- **Nhịp**: cắt cứng mỗi 1–3 s, camera luôn trôi nhẹ (push-in / quay bệ).

## Bộ máy tương ứng trong skill

| Thành phần mẫu | Code |
|---|---|
| vệ tinh tối / tự nhiên | `bando.NenVeTinh(kieu="toi"/"tu_nhien")` |
| camera bay + nghiêng | `bando.Cam`, `Cam.tron`, `Khung` |
| mây mở đầu | `bando.may_bay_vao`, `may_tren_dat` |
| vùng tô / khối nổi / tuyến sáng | `to_vung`, `khoi_noi`, `duong_sang` |
| tiêu đề 2 dòng, chip ngày, tên kênh, nguồn | `lop_chu.TieuDe`, `ChipNgay`, `TenKenh`, `Nguon` |
| thẻ số, biểu đồ, trích báo, checklist | `TheSo`, `BieuDoCot`, `TheBao`, `CheckList` |
| phụ đề karaoke | `PhuDeKaraoke` |
| tiêu đề số tròn, thẻ chỉ số icon, nhãn khối, phụ đề trái | `TieuDeSo`, `TheChiSo`, `NhanKhoi`, `PhuDeTrai` |
| chữ to theo cụm, chip nhãn, tiêu đề màu | `ChuTo`, `ChipNhan`, `TieuDeMau` |
| cảnh 3D | `examples/b_hoat_hinh_3d/canh_3d.py` (Blender) |
