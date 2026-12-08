---
name: video-giai-thich
description: "Dựng video giải thích dọc 9:16 kiểu TikTok/Reels theo 3 phong cách đã học: (C) bản đồ vệ tinh tối nghiêng 3D + số liệu, biểu đồ, thẻ trích báo, phụ đề karaoke; (A) bản đồ vệ tinh màu tự nhiên, vùng tô màu, tiêu đề số tròn cam, thẻ chỉ số có icon, phụ đề trái kiểu MC; (B) hoạt hình 3D Blender tông xanh lá, linh vật, chữ rất to theo từng cụm từ. Tự soạn kịch bản có nguồn, giọng AI tiếng Việt miễn phí, mốc từng từ, nhạc nén theo giọng, -14 LUFS. Dùng khi người dùng nói 'video giải thích', 'video bản đồ', 'bản đồ số liệu', 'kiểu Nhật An / kiểu metro', 'hoạt hình 3D kể chuyện', 'clip kiểu BigBoss demo', hoặc đưa chủ đề địa danh / quy hoạch / số liệu và muốn ra clip dọc."
---

# Video giải thích 9:16 — bản đồ số liệu · bản đồ + MC · hoạt hình 3D

Học từ 3 clip mẫu trong `D:\BigBoss AI\Demo` (08/12/2026). Phân tích chi tiết từng mẫu (bố cục, màu, cỡ chữ, nhịp): `references/phan-tich-mau.md`.
Demo đã dựng bằng chính bộ máy này (ví dụ chạy được): `examples/` — mỗi kiểu một file dựng, copy ra làm khung cho clip mới.

## Chọn kiểu

| Kiểu | Khi nào dùng | Hình chính | Chữ |
|---|---|---|---|
| **C — bản đồ số liệu** | địa danh, quy hoạch, BĐS, hạ tầng, có nhiều con số | vệ tinh Esri **tối, khử màu**, nghiêng 3D, mây bay vào, vùng tô/khối nổi, tuyến phát sáng, ghim | tiêu đề 2 dòng giữa trên (trắng + vàng), chip ngày, tên kênh, thẻ số navy, biểu đồ cột, thẻ trích báo, phụ đề karaoke vàng từ khoá |
| **A — bản đồ + MC** | so sánh vùng, sáp nhập, tuyến đường; có/không có MC | vệ tinh **màu tự nhiên**, vùng tô màu đậm viền trắng, tuyến vẽ dần; xen MC/flycam nếu có | tiêu đề **số tròn cam** ①②③ + hàng chỉ số, thẻ chỉ số icon nền xanh chanh, phụ đề trái có vạch vàng |
| **B — hoạt hình 3D** | ý tưởng, tư duy, so sánh khái niệm, kể chuyện ngắn 30–40 s | Blender EEVEE: linh vật đầu tròn mũ vàng, vật thể trên bệ phát sáng, tông xanh lá tối, đèn treo | chữ **rất to** in hoa giữa dưới theo từng cụm 1–2 từ, chip nhãn ("HƯỚNG 1"), tiêu đề màu phía trên, cắt cảnh 2–4 s |

## Quy trình (em tự làm hết, chỉ hỏi khi thiếu chủ đề)

1. **Kịch bản** 8–12 câu (30–60 s). Mỗi con số phải tra được nguồn (báo chính thống / văn bản nhà nước), ghi nguồn vào docstring file dựng và dòng `Nguon` ở chân khung.
   Số liệu các nguồn lệch nhau → chọn số của văn bản chính thức, hoặc tránh chủ đề đó.
2. **Giọng**: `giong.lam_giong(KB, thu_muc, giong.GIONG_NAM|GIONG_NU, "+8%")` → `giong.wav` + `moc.json` (mốc từng câu, từng từ).
   Edge TTS miễn phí, hay ngắt kết nối ngẫu nhiên — hàm đã tự thử lại, đổi cách gửi, tách câu theo dấu phẩy; không đặt `rate` khi gọi dịch vụ (chỉnh tốc bằng FFmpeg `atempo`).
   Mốc từng từ: faster-whisper large-v3-turbo (CPU int8) rồi gióng với kịch bản → chữ hiện **đúng lúc nói**.
3. **Hình**:
   - Kiểu C/A: `bando.NenVeTinh(kieu="toi"|"tu_nhien").chuan_bi([(zoom, bbox)...])` tải ô vệ tinh (cache `%LOCALAPPDATA%\video-giai-thich\tiles`),
     `Cam(lon, lat, m/px, nghieng, xoay, cy)` + `Cam.tron(a, b, u)` cho camera bay; `Khung(cam)` → `ve_nen_phang`, `to_vung`, `duong_sang`, `khoi_noi`, `may_bay_vao`, `chieu_man`, `hoan_thien`.
     Ranh giới: `vung_osm(osm_id)` (Nominatim), tuyến: `tuyen_osm(relation_id)` (API OSM chính thức — Overpass hay lỗi). Ranh tỉnh cũ trước sáp nhập: geoBoundaries ADM1.
   - Kiểu B: `examples/b_hoat_hinh_3d/canh_3d.py` — dựng cảnh 3D từ khối cơ bản (không cần tài sản ngoài), mỗi cảnh dựng riêng rồi render PNG; thời lượng lấy từ `moc.json`.
     Màu: view transform **Standard** + Medium High Contrast (AgX làm nhạt màu); bloom bằng Glare; vật liệu tối có **viền phát sáng** (Layer Weight → Emission).
4. **Chữ**: lớp trong `lop_chu.py` (mỗi lớp có `.ve(khung, t_tinh_tu_luc_hien)`), font Be Vietnam Pro (OFL, kèm trong `assets/fonts`).
5. **Xuất**: `dung.xuat(__file__, "ve_khung", dai, ra, giong, nhac)` — render song song (spawn Pool) → H.264 CRF 17, 30 fps; nhạc nén theo giọng (sidechain), chuẩn **-14 LUFS**.
   Luôn chạy `--thu` trước (1–2 khung mỗi câu), xem ảnh ghép, sửa bố cục rồi mới xuất cả clip.
6. **Soát**: xem ảnh ghép 1 khung/2 s của bản xuất + đo `ebur128` (I ≈ -14). Chữ không đè logo/tiêu đề, phụ đề không tràn, số liệu đúng nguồn.

## Luật đã rút ra khi làm demo

- Bản đồ dọc: tâm vùng cần xem phải nằm **giữa khung** (dùng `cy` của `Cam`); phối cảnh nghiêng đã tự bù để tâm không bị kéo xuống.
- Vùng ven biển: cắt ranh giới theo đường bờ (Natural Earth land) để không tô màu ra biển.
- Phụ đề karaoke gom cụm ≥3 từ, ngắt ở dấu câu; số và từ khoá tô vàng.
- Bán kính/kích thước động phải chặn dưới (`max(2, ...)`) — hàm `back()` có lúc âm làm OpenCV lỗi.
- Không có tư liệu MC/flycam (kiểu A) → thay bằng cảnh bay vệ tinh; có MC thì dùng `PhuDeTrai` bên trái, MC chiếm nửa dưới.
- Kiểu B: cảnh nào cũng có **một vật thể chính** được chiếu sáng + viền sáng; cắt cảnh theo câu (đổi cảnh trước câu mới 0,15 s), nảy nhẹ 4 % khi cắt.
- Chữ 3D trong Blender: font phải đủ dấu tiếng Việt (Georgia thiếu "Ớ" → ra ô vuông). Dùng Arial / Times New Roman / Be Vietnam Pro; soát ảnh thử trước khi render cả cảnh.
- Ghép "3 hướng" thành 3 cột: render dư đuôi các cảnh hướng 1–3 (`DUOI`) để cột nào cũng chuyển động.
- Blender trên ổ D từng hỏng file (lỗi NTFS) → dùng bản portable ở `%LOCALAPPDATA%\video-giai-thich\blender-4.5.x-windows-x64` (tải từ download.blender.org, so SHA-256).

## Cài đặt

```
python -m pip install -r .claude/skills/video-giai-thich/requirements.txt
```
FFmpeg trong PATH. Kiểu B cần Blender 4.5 LTS (portable, không cần cài). Máy có GPU NVIDIA thì EEVEE nhanh (~0,5 s/khung 1080×1920).
Nguồn ghi ở chân khung: "Ảnh vệ tinh © Esri, Maxar · Ranh giới © OpenStreetMap" (+ geoBoundaries nếu dùng).
