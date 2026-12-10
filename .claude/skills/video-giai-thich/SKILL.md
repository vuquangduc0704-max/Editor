---
name: video-giai-thich
description: "Dựng video giải thích dọc 9:16 kiểu TikTok/Reels theo 4 phong cách đã học: (C) bản đồ vệ tinh tối nghiêng 3D + số liệu, biểu đồ, thẻ trích báo, phụ đề karaoke; (A) bản đồ vệ tinh màu tự nhiên, vùng tô màu, tiêu đề số tròn cam, thẻ chỉ số có icon, phụ đề trái kiểu MC; (B) hoạt hình 3D Blender tông xanh lá, linh vật, chữ rất to theo từng cụm từ; (D) đồ hoạ vector 2D nền giấy kem, một nét mực biến hình xuyên suốt, thẻ ảnh thật pop up. Tự soạn kịch bản có nguồn, giọng AI tiếng Việt miễn phí, mốc từng từ, nhạc nén theo giọng, -14 LUFS. Dùng khi người dùng nói 'video giải thích', 'video bản đồ', 'bản đồ số liệu', 'kiểu Nhật An / kiểu metro', 'hoạt hình 3D kể chuyện', 'clip kiểu BigBoss demo', hoặc đưa chủ đề địa danh / quy hoạch / số liệu và muốn ra clip dọc."
---

# Video giải thích 9:16 — bản đồ số liệu · bản đồ + MC · hoạt hình 3D

Học từ 3 clip mẫu trong `D:\BigBoss AI\Demo` (08/12/2026). Phân tích chi tiết từng mẫu (bố cục, màu, cỡ chữ, nhịp): `references/phan-tich-mau.md`.
Demo đã dựng bằng chính bộ máy này (ví dụ chạy được): `examples/` — mỗi kiểu một file dựng, copy ra làm khung cho clip mới.

## Chọn kiểu

| Kiểu | Khi nào dùng | Hình chính | Chữ |
|---|---|---|---|
| **C — bản đồ số liệu** | địa danh, quy hoạch, BĐS, hạ tầng, có nhiều con số | vệ tinh Esri **tối, khử màu**, nghiêng 3D, mây bay vào, vùng tô/khối nổi, tuyến phát sáng, ghim | tiêu đề 2 dòng giữa trên (trắng + vàng), chip ngày, tên kênh, thẻ số navy, biểu đồ cột, thẻ trích báo, phụ đề karaoke vàng từ khoá |
| **A — bản đồ + MC** | so sánh vùng, sáp nhập, tuyến đường; có/không có MC | vệ tinh **màu tự nhiên**, vùng tô màu đậm viền trắng, tuyến vẽ dần; xen MC/flycam nếu có | tiêu đề **số tròn cam** ①②③ + hàng chỉ số, thẻ chỉ số icon nền xanh chanh, phụ đề trái có vạch vàng |
| **D — vector 2D giấy kem** | kể chuyện địa điểm/trải nghiệm, kịch bản yêu cầu "đồ hoạ vector", không có quay thực tế | nền giấy kem có vân, biểu tượng phẳng viền mực + bóng giấy, **một nét mực xuyên suốt biến hình** qua các cảnh (vd. ray → que xiên → vòm cửa), camera 2D phóng/thu; ảnh thật chỉ làm **thẻ polaroid pop up** có ghi tác giả + giấy phép | tiêu đề mục số tròn cam hiện **trước** phụ đề, phụ đề tối đa 2 dòng nền trắng (chữ đang đọc tô cam), bong bóng tin nhắn, chip nhãn địa điểm, câu hỏi kết khối mực |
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

## Kiểu D — vector 2D (học khi dựng clip Thủ Đức, 10/12/2026)

- Khung mẫu: `examples/d_vector_2d_thu_duc/dung_thuduc.py` — lớp `Cam` 2D (điểm giữa + phóng, `Cam.tron` nội suy log), bút `Ve` vẽ qua camera bằng OpenCV `LINE_AA` + `shift=4`,
  mỗi hình có bóng giấy lệch (7, 9); biểu tượng dựng bằng hàm (toa tàu, que xiên cá viên, giỏ, xe máy, ly nước, cân, bàn tay, vòm nhọn).
- **Nét biến hình**: lấy mẫu 2 đường cùng số điểm rồi nội suy (ray ngang → que xiên; que gập đôi → vòm nhọn chân trái–đỉnh–chân phải). Trước khi biến, làm mờ mọi thứ khác 0,5 s để chỉ còn nét đó.
- Chuyển cảnh: phóng sát vào biểu tượng (z≈7) rồi hoà 0,3 s sang cảnh sau đang thu từ z 1,35 → 1; cảnh kết thu ngược về sơ đồ mở đầu (vòng tròn câu chuyện).
- Mốc hình theo **từng chữ** (`t_tu(câu, chữ, lần)`): biểu tượng bật đúng lúc chữ được đọc. Chuyển cảnh chỉ bắt đầu **sau** khi câu cuối của mục đọc xong.
- Thẻ ảnh thật: Wikimedia Commons (CC0 / CC BY / CC BY-SA), dòng tác giả + giấy phép in ngay trên thẻ; ảnh không chụp đúng địa điểm ghi "(ảnh minh hoạ)". API Commons giới hạn tần suất → nghỉ 3–4 s giữa các lần tải.
- Hiệu ứng âm tự tổng hợp bằng numpy (`am_thanh.py`): tàu, xèo dầu, xe máy, chợ, chuông 2 nốt, "pốp" khi bật biểu tượng → trộn vào giọng trước khi `dung.xuat`.
- Edge TTS tiếng Việt chỉ có 2 giọng (HoaiMy, NamMinh), đều giọng Bắc — kịch bản đòi giọng miền Nam thì báo người dùng.
- Dữ liệu OSM vùng nhỏ: Overpass hay lỗi → dùng API chính thức `api.openstreetmap.org/api/0.6/map?bbox=...` (vùng < 0,25 độ²).

### Bản đồ kiểu ứng dụng bản đồ (Google Maps) — 10/12/2026, anh yêu cầu "dùng bản đồ Google Maps cho sinh động, chân thực"
- **Không tải ô bản đồ Google** (điều khoản cấm dùng ô ngoài API có key). Dùng `scripts/ban_do_duong.py`: tải OSM bằng API chính thức (chia ô, cache),
  tự vẽ nền đường phố theo màu Google (đường chính vàng viền cam, đường nhỏ trắng, nhà xám, cây xanh, sông xanh, tên đường xoay theo hướng đường).
  `NenDuong` dùng y như `NenVeTinh` → cùng camera nghiêng 3D của `bando`; trộn 2 lớp (đường phố ↔ vệ tinh `kieu="sang"`) bằng hệ số `lam` khi bay sát.
- `duong_di(du, a, b, uu_tien={"Võ Văn Ngân": 0.25})` — Dijkstra trên mạng đường OSM, ưu tiên đúng con đường kịch bản nhắc (không có ưu tiên thì hay rẽ hẻm).
- Giao diện quen mắt: thanh tìm kiếm gõ dần, ghim giọt nước rơi + nảy (icon tàu/ăn uống/chợ/trường/?), nhãn địa điểm chữ đậm viền trắng,
  đường đi xanh dương (66,133,244) viền đậm vẽ dần, thẻ địa điểm (ảnh nhỏ + tên + mô tả), "+ Thêm điểm dừng". Bầu trời khi nghiêng: sáng `(214,226,238)` (`chieu_man(..., troi=)`).
- Cảnh bay dọc tuyến: camera đặt trên đường đi, `xoay = huong_len(a, b)` để hướng đi luôn chỉ lên trên; tiêu đề mục đặt trên nền trắng để đọc được trên vệ tinh.
- Vật chuyển động trên mặt đất (tàu chạy theo tuyến metro, chấm xe máy trên xa lộ) vẽ vào `flat` nên nghiêng theo bản đồ. Ví dụ: `examples/d_vector_2d_thu_duc/dung_thuduc_v2.py`.
## Cài đặt

```
python -m pip install -r .claude/skills/video-giai-thich/requirements.txt
```
FFmpeg trong PATH. Kiểu B cần Blender 4.5 LTS (portable, không cần cài). Máy có GPU NVIDIA thì EEVEE nhanh (~0,5 s/khung 1080×1920).
Nguồn ghi ở chân khung: "Ảnh vệ tinh © Esri, Maxar · Ranh giới © OpenStreetMap" (+ geoBoundaries nếu dùng).
