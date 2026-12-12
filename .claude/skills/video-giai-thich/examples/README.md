# Ví dụ — 3 demo đã dựng (08/12/2026)

| Thư mục | Kiểu | Chủ đề | Lệnh |
|---|---|---|---|
| `c_metro_ban_do/dung_c.py` | C — bản đồ số liệu | Metro số 1 sau một năm chạy | `python dung_c.py --thu` → xem `thu_*.jpg` → `python dung_c.py` |
| `a_tphcm_moi/dung_a.py` | A — bản đồ vùng + chỉ số | TP.HCM mới sau hợp nhất 1/7/2025 | như trên |
| `d_vector_2d_thu_duc/` | D — vector 2D giấy kem (10/12/2026) | Một buổi chiều ở Thủ Đức có gì? | `python ../../scripts/giong.py kich_ban.json am --giong vi-VN-HoaiMyNeural --toc +6%` → `python am_thanh.py` → `python dung_thuduc.py --thu` → `python dung_thuduc.py` (v1 vector); `dung_thuduc_v2.py` (bản đồ kiểu Google); `dung_thuduc_v3.py` (bản đồ 2D + 3D, nhà mọc khối, cầu cạn) |
| `b_hoat_hinh_3d/` | B — hoạt hình 3D | Một chiếc xe, ba câu chuyện | `python -c "…giong.lam_giong(kich_ban.KB, 'am', …)"` → `blender -b -P canh_3d.py [-- --thu]` → `python dung_b.py` |

Mỗi file tự tìm `../../scripts` (bộ máy skill). Giọng sinh vào `am/`, ô vệ tinh cache ở `%LOCALAPPDATA%\video-giai-thich\tiles`.
Bản xuất ghi ra `../../ban_giao/` so với thư mục ví dụ — đổi `ra=` khi dùng cho dự án thật.

Dữ liệu trong `data/`: tuyến metro số 1 (OSM relation 11919223), ranh phường Bến Thành, ranh TP.HCM mới (OSM).
Hai file lớn không kèm repo, tải lại khi chạy demo A:
- `ne_10m_land.geojson` — Natural Earth 10m land (https://github.com/nvkelso/natural-earth-vector/raw/master/geojson/ne_10m_land.geojson)
- `vn_adm1_cu.geojson` — geoBoundaries VNM ADM1 simplified (https://github.com/wmgeolab/geoBoundaries/raw/main/releaseData/gbOpen/VNM/ADM1/geoBoundaries-VNM-ADM1_simplified.geojson)

Số liệu và nguồn ghi trong docstring đầu mỗi file dựng.

Kiểu D: ảnh thẻ pop up đặt trong `anh/` (tải từ Wikimedia Commons theo danh sách trong docstring, không kèm repo); nhạc đặt `nhac.mp3` (Mixkit "Sounds Good").

Kiểu I (cắt dán giấy): `k_cat_dan_giay/demo_cat_dan.py <ra.mp4>` — demo 12 s không tiếng, thử đủ đồ vật (nhãn xé, gắp thú, lịch bóc, đồng hồ lật, trục năm, bản đồ giấy); nội dung minh hoạ, không phải số liệu thật.
