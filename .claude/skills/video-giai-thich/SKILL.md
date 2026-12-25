---
name: video-giai-thich
description: "Dựng video giải thích dọc 9:16 kiểu TikTok/Reels theo các phong cách đã học: (C) bản đồ vệ tinh tối nghiêng 3D + số liệu, biểu đồ, thẻ trích báo, phụ đề karaoke; (A) bản đồ vệ tinh màu tự nhiên, vùng tô màu, tiêu đề số tròn cam, thẻ chỉ số có icon, phụ đề trái kiểu MC; (B) hoạt hình 3D Blender tông xanh lá, linh vật, chữ rất to theo từng cụm từ; (D) đồ hoạ vector 2D nền giấy kem, một nét mực biến hình xuyên suốt, thẻ ảnh thật pop up; bản đồ kiểu Google Maps kết hợp 2D + 3D (nhà mọc khối, cầu cạn); (E) vệ tinh tối tiêu đề vàng ánh kim, (F) viền vùng neon + checklist, (G) bản đồ xám tối giản phụ đề viền đen; (H) 'giải mã dòng tiền' nền b-roll tối, tiêu đề serif đậm từ khoá cam gạch chân, đồ hoạ số liệu ẩn dụ (chồng xu, lưới 100 ô, con dấu BÁN/MUA), dòng thời gian xuyên suốt; (I) 'cắt dán giấy' nền giấy kẻ ô vò nhàu, thanh chương i/n, nhãn băng keo xé vàng/đỏ, gắp thú, lịch bóc, đồng hồ lật số, máy bay giấy trên trục năm, bản đồ giấy kem quận tô vàng; giải thích giao thông/kẹt xe (chia đôi HÔM QUA|HÔM NAY, chấm xe từ hẻm dồn ra trục lớn trên tuyến OSM thật, hàng xe dài dần ở điểm thắt, mô phỏng chu kỳ đèn). Tự soạn kịch bản có nguồn, giọng AI tiếng Việt miễn phí, mốc từng từ, nhạc nén theo giọng, -14 LUFS. Dùng khi người dùng nói 'video giải thích', 'video bản đồ', 'bản đồ số liệu', 'kiểu Nhật An / kiểu metro', 'hoạt hình 3D kể chuyện', 'clip kiểu BigBoss demo', 'giải mã dòng tiền', 'kiểu mag.studio / Trà Đá Biz', 'video phân tích doanh nghiệp', 'kẹt xe', 'giao thông', 'sao sáng nào cũng kẹt', 'cắt dán giấy', 'kiểu Thổ Địa', 'vì sao X chọn Y', 'lịch sử địa điểm', hoặc đưa chủ đề địa danh / quy hoạch / số liệu và muốn ra clip dọc."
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
| **I — cắt dán giấy** | "vì sao X chọn Y", lịch sử địa điểm/thương hiệu địa phương, khu đất & quy hoạch | giấy kẻ ô vò nhàu, bản đồ giấy kem quận tô vàng, đồ vật cắt dán (gắp thú, lịch bóc, đồng hồ lật, máy bay giấy, người que) | thanh chương `i/n` trên cùng, nhãn băng keo xé vàng/đỏ + dòng phụ nghiêng, KHÔNG phụ đề chạy, chip nguồn đáy |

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

### Bản đồ kết hợp 2D + 3D — 10/12/2026, anh yêu cầu "kết hợp 2D và 3D hơn nữa ở các đoạn bản đồ"
- Ví dụ: `examples/d_vector_2d_thu_duc/dung_thuduc_v3.py`. **3D**: nhà dựng khối từ dấu nhà OSM (`building:levels` × 3,3 m, không có thì 6,5–16,5 m theo băm id),
  chiếu vector hoá (`flat_vec` → `perspectiveTransform`), chiều cao px = mét × px/m tại chỗ × (0,18 + 1,05·nghiêng); vẽ xa → gần, tường sáng theo hướng, mái màu sa bàn trắng,
  công trình chính tô màu (ga xanh, chợ cam); **mọc lên theo sóng** từ điểm đang kể (trễ theo khoảng cách), hạ xuống khi về bản đồ 2D. Bỏ nhà sát đường chân trời (lơ lửng).
  Cầu cạn metro nổi trên trụ (~34 m/trụ), tàu chạy trên mặt cầu.
- **2D**: bản đồ đường phố phẳng ở đoạn mở/kết; ghim, đường đi, nhãn, sticker tròn viền trắng (vẽ bằng bút kiểu D) và thẻ hình vẽ 2D dán trên nền 3D.
- **Ảnh minh hoạ phải đúng thời điểm hiện tại + đúng địa điểm**: ảnh cũ (vd. chợ chụp 2014) hoặc chụp nơi khác → bỏ, thay bằng hình vẽ 2D/mô hình 3D, báo người dùng xin ảnh mới.
  Chú thích ảnh ghi năm chụp. Đoạn cần nhiều ảnh thật (vd. chợ): thẻ ảnh lớn zoom chậm (`the_kb`, Ken Burns) lia đúng chi tiết lời đang nói
  (vòm cửa → đỉnh mái nhọn, có vòng đánh dấu + chip), tối nền 3D 30 % khi ảnh nổi; đoạn "từ xa | lại gần" ghép đôi 2 thẻ nghiêng ±3°; nhãn/sticker 2D bật theo từng chữ.

## Kiểu E / F / G — học 3 mẫu TikTok bản đồ (10/12/2026)
Phân tích: `references/mau-tiktok-ban-do.md`. Lớp đồ hoạ: `scripts/phong_cach_ban_do.py` (mỗi lớp có `.ve(fr, t)` như `lop_chu`).

| Kiểu | Khi nào | Nền | Chữ / đồ hoạ |
|---|---|---|---|
| **E** "Sài Gòn trên bản đồ" | lịch sử, địa danh, đổi tên đường | `nen_toi_ve_tinh` (vệ tinh tối khử màu) | `TieuDeHaiTang` (dòng nhỏ trắng + dòng to vàng ánh kim, tên cũ mờ phía sau), `gach_ten_cu`, tuyến vàng dày vẽ dần, `NhanVienThuoc`, ảnh tư liệu nhỏ có năm + nguồn |
| **F** "Võ Nam" neon | dự án, quy hoạch, tiến độ hạ tầng | vệ tinh tối nhẹ | `vung_neon` + `SoNeon` ("14,01 HA"), `tuyen_neon` mỗi hạng mục một màu (`NEON`), `ChipVang` ("TIN VUI 1/3"), `mo_nen` + `CheckListNeon` |
| **G** "Fujihome" sáng | so sánh khu vực, chọn chỗ ở, đi lại, clip dài | `nen_sang_toi_gian` / bản đồ xám nhạt, ranh giới đen dày | `TieuDeTraiTren` (chip đen + tiêu đề đen đậm), `PhuDeVienDen` (trắng viền đen, từ khoá vàng), `HopChuThich`, `vong_net_dut`, `dau_x`, `DongHo` |

Luật chung rút ra: một ý = một thay đổi trên bản đồ (không đứng yên > 3 s); tiêu đề đoạn luôn hiện; mã màu nhất quán theo hạng mục; số liệu to đặt ngay trên bản đồ;
ảnh thật nhỏ có năm + nguồn, ảnh AI ghi "ảnh minh hoạ AI"; nguồn dữ liệu bản đồ chữ nhỏ trên khung; kết bằng câu hỏi tương tác.

## Kiểu H — "Giải mã dòng tiền" (học mẫu Facebook Reels, 11/12/2026)
Phân tích đầy đủ (cấu trúc kịch bản, bố cục, bảng hàm): `references/mau-giai-ma-dong-tien.md`. Lớp đồ hoạ: `scripts/phong_cach_giai_ma.py`; ảnh thử: `examples/h_giai_ma/thu_h.py <ảnh nền>`.

- **Khi nào:** kinh doanh, doanh nghiệp, thị trường xe, dự án, "tiền đi đâu / vì sao". Clip dài 1–4 phút, kể theo chương.
- **Kịch bản:**
  - móc nghịch lý (3 sự việc có vẻ trái nhau);
  - một câu hỏi lõi ("Ai đang giữ khoản nợ?");
  - các chương theo mốc thời gian, mỗi con số kèm **ẩn dụ đời thường** (1 đồng ↔ 14 đồng nợ, bán nhà rồi thuê lại, 100 chỗ có 67 xe);
  - so sánh với tiền lệ;
  - lật lại để giải nghịch lý;
  - "hãy nhìn 3 thứ" ①②③;
  - CTA, rồi câu chốt lặp lại câu mở (vòng lặp).
- **Hình:**
  - b-roll thật tối ~30 % làm nền suốt chương, không nền đen trơn;
  - kicker cam in hoa "MỐC · CHỦ ĐỀ" + tiêu đề serif đen đậm (`NotoSerif-Black`) căn trái, từ khoá cam gạch chân (`TieuDeSerif(["Nợ *đi theo*", "nhà máy"])`);
  - không phụ đề chạy theo lời.
- **Đồ hoạ số liệu ẩn dụ:**
  - `SoDem` (đếm lên), `ChongXu`, `LuoiO`, `CotSoSanh`, `thanh_tien_do`, `TheSoToi`;
  - ảnh: `the_anh` + `ConDau` (BÁN/MUA/DỪNG), `o_logo`, `Chip`;
  - sơ đồ: `so_do_nha`, `xe_cam_bien`;
  - bản đồ: `bando` + `ghim`, `cung_bay`, `TheLichTrinh`.
- **Dòng thời gian làm xương sống** (`DongThoiGian` + `vach_do`): thẻ số đã nói được ghim lên trục. Chuyển chương thì máy lùi ra trục rồi lướt tới mốc mới. Kết bài thu toàn trục + `CheckSoTron`. CTA dùng `cta_kenh`, chuyển cảnh dùng `chuyen_mo` (nhoè–nét).
- **Nhịp:** hình đổi mỗi 2–4 s (thêm thẻ, chip, dấu, số); số đếm lên đúng lúc giọng đọc tới. Vùng trên ~280 px và dưới y 1540 để trống cho giao diện nền tảng.

## Review địa điểm "X có gì chơi?" — kết hợp các kiểu (11/12/2026, clip "Thủ Đức có gì chơi?")
Ví dụ chạy được: `examples/i_review_dia_diem/dung_choi.py` (+ `kich_ban.json`; đặt `nhac.mp3` cạnh file).
- **Bản đồ:** vệ tinh thật `NenVeTinh(kieu="sang")`. Mức z12 → z18 quanh từng điểm. Mở đầu ở góc rộng (trung tâm thành phố) rồi bay vào vùng, ghim rơi đúng chữ ("ăn uống" / "giải trí" / "hẹn hò").
  - Mỗi điểm: bay xuống nghiêng ~0,5; **nhà OSM mọc khối 3D theo sóng** từ điểm đó (`song_nha`); con đường chính phát sáng; biển tên đường xanh; ghim quán ăn thật từ OSM.
  - Chuyển điểm: `cung_bay` cam/tím giữa 2 ghim lúc máy lên cao rồi hạ xuống điểm sau. Trung tâm thương mại dùng `khoi_noi` (khối tím); hồ dùng `to_vung` (nước xanh viền sáng), kênh dùng `duong_sang`.
  - Bản đồ đường phố OSM chỉ phủ vùng đã tải → vùng rộng 8 km thì nền dùng vệ tinh, đường quan trọng vẽ sáng đè lên.
- **Chữ:** tiêu đề kiểu H (kicker "01 · PHỐ ĂN VẶT" + serif đậm từ khoá cam) trên **dải tối phía trên** (`dai_toi`) để đọc được trên ảnh vệ tinh sáng. Phụ đề kiểu G (`PhuDeVienDen`, y≈1420, ≤6 chữ/nhịp, tên địa điểm vàng). Chip, con dấu ("CẢ TÚI ĐỒ ĂN!", "HỢP LÝ!", "LÝ TƯỞNG!") bật đúng chữ.
- **Cảnh minh hoạ vector** xen giữa bản đồ (chuyển bằng `chuyen_mo`):
  - phố ăn vặt chiều → tối, món ăn bật theo lời;
  - gag "dự định 1 ly → thực tế cả túi";
  - mặt cắt trung tâm thương mại 4 tầng (thang cuốn chạy, tầng sáng theo lời);
  - nắng | mưa tách đôi → vào trong;
  - hồ hoàng hôn → đêm, **nhạc nước** cột nước đổi màu có phản chiếu;
  - checklist lịch trình.
- **Ảnh thật cho từng địa điểm** (anh yêu cầu 11/12/2026, `the_that` / `hien_that` trong ví dụ):
  - **Nguồn:** tìm trên Wikimedia Commons bằng `list=geosearch` quanh toạ độ điểm (bán kính 800–1500 m), xem cả ảnh của các tác giả hay chụp khu đó (`usercontribs`). Openverse dùng để dò thêm.
  - **Đúng chỗ:** lấy `prop=coordinates` rồi đo khoảng cách tới đường OSM. Ảnh cách tên đường dưới ~20 m mới được ghi tên đường đó.
  - **Đúng thời điểm:** chỉ dùng ảnh chụp ≥ 2023. Ghi tháng/năm, tác giả và giấy phép ngay trên thẻ.
  - **Cách hiện:** thẻ viền trắng có nhãn cam "ẢNH THẬT", nghiêng ±2°, nền bản đồ tối 30–55 % khi thẻ hiện. Mỗi thẻ đứng 1,5–2,5 s, bật đúng chữ.
  - **Thiếu ảnh:** không có ảnh mặt tiền hay món ăn thật thì giữ hình vẽ và báo người dùng.
  - **Commons thiếu ảnh mặt tiền toà nhà:** thử ảnh đường phố 360° của KartaView (CC BY-SA 4.0, không cần khoá).
    - Gọi `https://api.kartaview.org/2.0/photo/?lat=..&lng=..&radius=250&itemsPerPage=50`; trường `address` của sequence cho biết ảnh chụp trước toà nào.
    - Tải `imageProcUrl` (máy chủ storage*.openstreetcam.org hay bị chặn, phải dùng link cdn.kartaview.org).
    - Ảnh 360° dạng equirectangular: cắt dải ngang hướng về toà nhà, nối hai mép trái–phải nếu toà nằm vắt qua mép.
    - Ghi ngày chụp `shotDate` lên thẻ. Mặt người trong ảnh đã được KartaView làm mờ sẵn.
    - Ví dụ: ảnh Gigamall toàn cảnh có logo, chụp góc Đường số 20 – Phạm Văn Đồng.
- **Kết:** thu về bản đồ toàn vùng, mỗi câu tóm tắt nhấn ghim tương ứng (phóng 1,35×) + chip, ghim "?" xám + cung bay + hộp bình luận.
- **Số liệu trong kịch bản người dùng gửi cũng phải kiểm.** Đo được trên OSM thì đo, ví dụ diện tích hồ bằng công thức shoelace trên polygon. Sai thì đọc câu an toàn hơn và báo người dùng.

## Giải thích giao thông / kẹt xe — "Sao sáng nào cũng kẹt?" (11/12/2026, clip Thủ Đức kẹt xe)
Ví dụ chạy được: `examples/j_giao_thong/` — `lay_tuyen.py` (chuẩn bị tuyến từ OSM) → `am_thanh.py` (hiệu ứng + ngắt nhạc) → `dung_ketxe.py` (+ `canh_vector.py`, `kich_ban.json`).
- **Mở/kết chia đôi "HÔM QUA | HÔM NAY"** (ô trên/dưới cho khung dọc): mỗi ô có đồng hồ kim + số, xe máy (mũ cam = "mình"), xe buýt, đèn đỏ.
  Câu "đi sớm 10 phút" → kim đồng hồ ô HÔM NAY tua lùi + chip xanh; câu chốt → cả 2 xe dừng sau xe buýt, kim tua tới, con dấu đỏ "KẸT SỚM 10 PHÚT!".
  **Ngắt nhạc trước câu chốt** (đặt âm lượng nhạc 0 từ đầu câu chốt, vào lại đúng lúc đóng dấu) — làm trong `am_thanh.py` trước khi đưa vào `dung.xuat`. Kết: quay lại màn chia đôi, xe HÔM NAY nhích lên một chút, câu hỏi giữ ≥ 2 s.
- **Tuyến thật từ OSM**: `duong_di` với `uu_tien` đúng tên đường (Quốc lộ 13, Cầu Bình Triệu 2, Xô Viết Nghệ Tĩnh; Phạm Văn Đồng, Cầu Bình Lợi). Giao lộ tìm bằng **nút chung** của 2 đường cùng tên
  (không có nút chung = cầu vượt/hầm → lấy cặp điểm gần nhất). Nhánh nhập vào trục = đường có đầu mút nằm trên trục.
- **Chấm xe từ hẻm dồn ra trục lớn**: dựng đồ thị đường một lần, chạy **Dijkstra ngược từ 2 điểm đích** (trục lớn rẻ hơn ×0,3) → mỗi nút hẻm có sẵn đường đi; gán đích theo trục **gần nhất về địa lý**
  (gán theo chi phí thì mọi chấm dồn về một trục). Màu chấm theo trục (cam QL13, tím PVĐ), có đuôi ngắn; trục phát sáng đúng chữ đọc tên đường.
- **Hàng xe dài dần ở điểm thắt** (`hang_xe_tuyen`): xe chạy tự do tới đuôi hàng `sB − Q(t)` thì bị nén (×0,13) và đổi màu đỏ; Q(t) tăng theo lời ("xe sau vẫn tới đều").
  Chấm "MÌNH Ở ĐÂY" cam ở đuôi hàng + nét đứt tới cầu. Đoạn hẹp tô đỏ phát sáng. Chấm trắng phải có **viền tối** mới đọc được trên ảnh vệ tinh; chấm ≥ 8 px.
- **Cảnh "Ví dụ minh họa" chu kỳ đèn** (`canh_vector.hang_xe`): nhìn từ trên, 6 làn, vạch dừng; chu kỳ (a0, a1, g0, g1): 40 xe tới đều, đèn xanh cho 30 xe qua (số qua liên tục `E(t)`).
  Xe j giữ làn j % 6, hàng = (j − E)/6 → hàng chờ tự dồn lên; bộ đếm XE TỚI 40 / XE QUA 30 / CÒN CHỜ 10 → 20 → 30. Câu "đèn xanh mà xe mình vẫn đứng yên": **làn sóng xuất phát** chỉ cho vài hàng đầu nhích, xe "mình" ở cuối có vòng cam đứng yên.
  Nhãn "VÍ DỤ MINH HỌA" hiện suốt cảnh vì số liệu chỉ minh hoạ.
- Biển/ghim chiếu từ bản đồ có thể bay lên vùng tiêu đề khi camera nghiêng → **ẩn khi y < 640–700**. Chip đặt dưới phụ đề (y ≈ 1560) nếu trùng nhãn trên bản đồ.
- Ảnh thật: Commons quanh QL13 / cầu Bình Triệu / Phạm Văn Đồng chỉ có ảnh Panoramio cũ (trước 2016) → không dùng (luật ảnh phải mới), báo người dùng.

## Kiểu I — "Cắt dán giấy / sổ tay địa phương" (học mẫu TikTok @thodiatimtro, 12/12/2026)
Phân tích đầy đủ: `references/mau-cat-dan-giay.md`. Bộ đồ hoạ: `scripts/phong_cach_cat_dan.py` (ảnh thử `D:\BigBoss AI\Mau_TikTok_thodiatimtro\thu_kieu_I.jpg`).
- Dùng cho: "vì sao X chọn Y", lịch sử một địa điểm/thương hiệu ở địa phương, khu đất & quy hoạch, review khu vực có vài số liệu nhỏ. Giọng kể chậm rãi, KHÔNG phụ đề chạy — chữ là nhãn.
- Khung: `P.nen()` (giấy kẻ ô vò nhàu + dải xanh rêu trên) → `ThanhChuong(series, chương, i, n, kenh)` giữ suốt → nội dung → `Nguon("Theo … (năm)")` đáy.
- Chữ: `Nhan([...], "vang"|"do"|"trang"|"reu", co, goc, phu=...)` — ý chính băng vàng, nhấn mạnh nhãn đỏ, dòng chữ thường tự thành nghiêng nhỏ; `ConDauVien("ĐẦU TIÊN")`. Tối đa 3 nhãn cùng lúc, mỗi nhãn xoay ±3–6°.
- Đồ vật: `GapThu` (kẹp thả từ trên, gắp/nhấc vật = chuyển ý, dùng 4–6 lần/clip), `LichBoc` (lật năm), `DongHoLat` (ngày khai trương), `TrucThoiGian` (máy bay giấy bay giữa các năm), `nguoi_que`, `vung_sang` (đèn sân khấu khi trích lời ai đó), `bong_noi` ("…" mời bình luận), `the_anh_giay` (ảnh thật dán giấy xé + chú thích), `nhan_minh_hoa()` cho hình vẽ.
- Bản đồ: `BanDoGiay(vung_px, nhan, duong, noi_bat)` — đa giác ranh giới (OSM, chiếu ra pixel) phẳng màu kem, vùng đang nói tô vàng, ranh nét đứt xanh rêu, đường đỏ mảnh + `ghim_do()`.
- Kịch bản: 4–6 chương có tên 2–4 chữ; câu hỏi "vì sao" → mỗi lý do 1 chương → mốc thời gian → ngày chốt → gom lý do thành "2 mảnh ghép" → hỏi ký ức người xem + "BÌNH LUẬN NHA!".
- Nhịp: 1 nhãn/vật mới mỗi 1–2 s, vào bằng "dán bốp" (phóng 0.55→1 có nảy 0.35 s); không khung nào đứng yên quá 2 s.
- Không chép hình, chữ, nhân vật, tên kênh của mẫu — chỉ học cách làm. Ảnh thật theo luật chung (đúng chỗ, đúng thời điểm), còn lại vẽ phẳng + chip MINH HOẠ.

## Học từ OpenMontage (11/12/2026)
Chi tiết, thông số, nguồn và **checklist soát trước khi giao** nằm ở `references/hoc-openmontage.md`. Chỗ nào vênh với luật ở trên thì **luật ở trên thắng**.

- **Hook 3 giây:**
  - khung 0 đã có chuyển động, chữ hook hiện trong 0,5 s đầu, giọng vào ngay;
  - hook ≤ 25 chữ, có số liệu có nguồn, không chào hỏi;
  - nối ý bằng "nhưng / vì vậy" (không "và rồi"), nêu ngộ nhận trước rồi lật lại.
- **Ngân sách chữ đo thật:** giọng Edge +8 % ≈ **4,3 chữ/s**, tức 30 s ≈ 115–130 chữ, 60 s ≈ 230–260 chữ. Câu nào dài hơn dự kiến > 15 % thì viết lại.
- **Kịch bản:** mỗi câu có `"hinh"` và `"may"`, tả bằng hình chứ không bằng tính từ cảm xúc.
- **Nhịp dựng:**
  - giữ 1,5–3 s sau khi phần tử lộ ra, phần tử vào so le 0,1–0,2 s, ≤ 3–4 phần tử mới cùng lúc;
  - chuyển động không tuyến tính (`ease` vào, `u**3` ra, `back` bật);
  - mỗi clip chỉ 2–3 loại chuyển cảnh, mỗi loại một nghĩa;
  - ≥ 3 loại cảnh, không quá 3 cảnh liền nhau cùng loại.
- **Số liệu:**
  - < 3 số thì dùng thẻ số; cột ≤ 7, đường ≤ 12 điểm, vành khuyên ≤ 5 lát;
  - trục từ 0, biểu đồ phẳng (vẽ sau `chieu_man`);
  - điểm chính màu nhấn, phần còn lại mờ 30 %;
  - biểu đồ ≥ 3 số đứng yên ≥ 3 s;
  - tiêu đề biểu đồ ≥ 32 px (`BieuDoCot` đang 30 px).
- **Vùng an toàn chung 900×1400** (x 90–990, y 260–1660). Né thêm cột nút bên phải TikTok (x > 960, y 900–1600).
- **Chữ:**
  - chữ đứng ≥ 1 s cho mỗi 13 ký tự, tương phản ≥ 4,5:1 bằng viền hoặc dải tối, không bằng glow;
  - font TTF đầy đủ dấu;
  - không lặp phụ đề với chữ đọc nguyên văn.
- **Gu:**
  - viết một câu "đọc thiết kế" cho mỗi clip, đặt 3 núm đa dạng / chuyển động / mật độ;
  - thiết bị đặc trưng chỉ ở 1–2 nhịp đỉnh;
  - thử "đổi tiêu đề có thành clip khác không".
- **Công cụ:** giữ bộ máy Python khung-theo-khung (tất định, `rng` có hạt giống). Blender chỉ khi không gian là khái niệm. Manim cho đồ thị hàm.
- **Soát sau xuất:**
  - `ffprobe` (có tiếng, ±5 % độ dài);
  - faster-whisper nghe lại file xuất (≥ 80 % số chữ, chữ cuối đủ);
  - xem ảnh thu nhỏ 360×640.

## Cài đặt

```
# máy cài bằng CAI-DAT-EDITOR.bat: đã có sẵn, dùng OpenMontage\.venv\Scripts\python.exe
python -m pip install -r .claude/skills/video-giai-thich/requirements.txt
```
FFmpeg trong PATH. Kiểu B cần Blender 4.5 LTS (portable, không cần cài). Máy có GPU NVIDIA thì EEVEE nhanh (~0,5 s/khung 1080×1920).
Nguồn ghi ở chân khung: "Ảnh vệ tinh © Esri, Maxar · Ranh giới © OpenStreetMap" (+ geoBoundaries nếu dùng).

### Kiểu I cho clip lịch sử / địa giới hành chính (clip "Nguồn gốc quận Thủ Đức", 15/12/2026)
Ví dụ chạy được: `examples/l_lich_su_dia_gioi/` — `giong.py kich_ban.json am` → `am_thanh.py` → `dung_nguongoc.py` (đặt `nhac_goc.mp3` cạnh file).

**Khung dựng chung cho series kiểu I (15/12/2026, "Xe Ôm Biết Tuốt")** — `scripts/khung_cat_dan.py`: gom sẵn mốc lời (`ts/te/tt`), phụ đề đổi chữ → số,
nhãn giấy, dấu, `minh_hoa`, vòng `dem_nguoc`, thanh chương, chip nguồn, tờ giấy quét giữa chương, ảnh soát `--thu`. Mỗi tập chỉ viết các cảnh `c1(fr, t)…` + `K.cau_hinh(...)`.
`giong.py` nay đọc trước các câu song song (4 luồng), giữ kho `_giong/_kho` nên chạy lại không phải đọc lại, và tự cắt lặng khi câu phải tách đôi.
Món ăn / quy trình: vẽ bằng vector từng trạng thái (bọc → cán → cuộn → cán → nướng → bẻ đôi), đổi trạng thái đúng chữ trong lời; mảng bóc vỏ phải có mép cong + thấy mặt trong, không cắt vuông.
- **Mảnh bản đồ = ranh giới thật**, cắt thành tờ giấy rời: tách (huyện → 3 quận), ghép lại (TP), đặt phường mới lên ranh quận cũ. Ranh giới quận/huyện trước 2021: geoBoundaries `VNM/ADM2` (CC BY, ghi nguồn);
  ranh phường/xã sau 07/2025: Nominatim `polygon_geojson=1`. Nhãn không che mảnh đang nói → đặt ra ngoài, nối vạch đỏ.
- **Câu đố mở đầu**: hai tấm bảng treo + vòng đếm ngược 2 giây (nhạc hạ xuống), đáp án quay lại ở chương sau bằng trục thời gian + con dấu.
- **Câu thơ/trích dẫn**: dải giấy ngang đủ rộng để mỗi câu nằm trọn 1 dòng, hiện từng chữ theo lời đọc, tô vàng cụm chính. Vẽ mọi từ trên ô cao cố định để chung chân chữ.
- **Giả thuyết chưa chắc**: giữ nhãn "MỘT CÁCH GIẢI THÍCH…" suốt đoạn, đóng dấu "CÒN BÀN LUẬN"; nhân vật lịch sử vẽ dáng tượng trưng không nét mặt + chip MINH HOẠ. Chữ Hán: đối chiếu nguồn từng mặt chữ, phông `msjhbd.ttc`.
- Phụ đề: lời đọc viết số bằng chữ, `moc_sub()` đổi lại thành số và ngắt theo dấu câu.
- **Lỗi đã gặp**: (1) câu bị `giong.py` tách đôi để đọc lại → có khoảng lặng >1 s giữa câu: soát `moc.json` và cắt lặng bằng `silenceremove=stop_periods=-1`;
  (2) KHÔNG dùng `hash()` chuỗi làm seed (mỗi tiến trình ra số khác → mép giấy nhấp nháy), dùng `zlib.crc32`.
- **Tách lớp cho CapCut** (`lop_capcut.py`, chạy sau khi anh duyệt): không sửa file dựng, chỉ thay tạm hàm `nhan/dau/pop` để ghi lại mốc, rồi xuất hình từng cảnh không chữ + mỗi nhãn 1 MOV trong suốt
  + thanh chương / nguồn / giấy chuyển cảnh / phụ đề riêng; danh sách lớp + khung bắt đầu ở `capcut/lop.json`. Đưa vào xong phải ghép lại theo đúng track trong draft và so với bản duyệt (lệch TB ~1/255 là khớp).

## Cảnh thật chạy song song với hình vẽ (15/12/2026, Bánh pía v3)
Clip kiểu I **không chỉ có minh hoạ**: nói về món ăn / sản phẩm / nơi bán / cách làm thì phải có cảnh thật (sản phẩm, gian hàng, người mua, người ăn, thao tác làm).
- **Tìm**: YouTube lọc giấy phép Creative Commons (`yt_dlp` với URL tìm kiếm kèm `&sp=EgIwAQ%3D%3D`), đọc lại trường `license` của TỪNG video phải là *Creative Commons Attribution*; loại video ghép lại của người khác, ảnh AI.
- **Cắt**: khai báo trong `scripts/hinh_that.py` (bảng `NG`, `ID`, `C` là ví dụ của tập Bánh pía: nguồn, giây, tốc độ, cỡ thẻ, khung cắt bỏ logo) → `python hinh_that.py` cắt sẵn JPG → `that(fr, t, [("ten", giây)…], x, y)`.
- **Bắt buộc** chạy `do_cat.py` (dò điểm chuyển cảnh) và xem khung ĐẦU + CUỐI từng cảnh: giây ước lượng từ contact sheet hay lệch 0,3–0,7 s, lọt shot trước hoặc phụ đề gốc.
- **Bố cục**: trên = hình vẽ giải thích (thu ~0,68–0,85), dưới = đúng thao tác đó ngoài đời; nhãn bước nằm giữa. Thẻ ảnh không che nhãn địa danh trên bản đồ.
- **Ghi nguồn**: nhãn "Video: <kênh> · CC BY" trên thẻ + `NGUON_HINH.txt` để dán vào mô tả bài đăng.
- Đổi hình không đổi tiếng: so MD5 phần tiếng với bản trước để chắc giọng/nhạc giữ nguyên.
