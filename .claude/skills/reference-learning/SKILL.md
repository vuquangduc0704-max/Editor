---
name: reference-learning
description: "Phân tích video mẫu và lưu thành công thức dựng dùng lại: nhịp cắt, độ dài cảnh, chuyển động máy, speed ramp, bảng màu, BPM, tỉ lệ cắt đúng phách, mạch kể; so bản nháp với mẫu; áp công thức vào nhạc mới. Dùng khi người dùng gửi clip mẫu và nói 'học clip này', 'phân tích video mẫu', 'làm giống clip này', 'lưu công thức', 'reference', 'so với mẫu'."
---

# Học video mẫu

```bash
<python> scripts/hoc_mau.py hoc mau.mp4 --ten teaser_x --ra <thư mục dự án>
<python> scripts/hoc_mau.py so-sanh nhap.mp4 --mau teaser_x
<python> scripts/hoc_mau.py ap-dung --mau teaser_x --nhac bai.mp3 --tu-giay 29 --dai 20 --ra khung.json
<python> scripts/hoc_mau.py danh-sach
```
## Quy trình
1. Anh gửi link TikTok/Facebook → tải về thư mục dự án; dài hơn 10 phút thì cắt đoạn cần học.
2. `hoc` → **MỞ bảng khung hình `_khung.jpg`** rồi ghi vào `nhan_xet` trong `thu_vien/<tên>.json`: `mạch` (thứ tự ý), `màu`, `chữ` (kiểu, vị trí, cỡ), `hiệu ứng`, `lưu ý`. Máy không tự đo được mấy mục này; chưa ghi là chưa học xong. Chạy lại `hoc` cùng tên vẫn giữ nhận xét.
3. `ap-dung` ra danh sách cảnh có `t0`, `t1`, cú máy, cờ speed ramp → điền `source` (cảnh thật của anh) → dựng. Hiệu ứng/chữ/3D gọi 7 skill kia.
4. Có nháp → `so-sanh`, sửa chỗ lệch lớn rồi mới gửi anh.
5. Mẫu mới học xong → commit + push (chỉ số liệu; KHÔNG đưa video/khung hình của người khác vào repo).

## Chọn công thức có sẵn (12/2026)
| Việc | Công thức |
|---|---|
| quảng cáo bi LED/đèn, có tháo rời | `den3d_be_da_xanh_thao_vong_quanh` (hợp nhất), `den3d_thao_tung_mon_nen_khoi` |
| một cú máy liền, bay vào ruột | `den3d_mot_cu_may_bay_vao_chip` |
| teaser sang, tối, hé dần | `teaser_he_sang_den_ruot_may`, `teaser_nen_den_nhieu_mau_san_pham` |
| teaser chữ xen hình | `teaser_chu_chieu_sang_nen_den`, `teaser_den_chu_xen_canh` |
| teaser kiểu Auto365 | `teaser_dem_nguoc_do`, `teaser_do_cam_ke_chuyen`, `teaser_tim_hong_glitch`, `teaser_xanh_neon_cong_nghe` |

**Mạch quảng cáo đèn 3D rút từ 3 mẫu**: sản phẩm + mã (3 s) → mỗi góc một điểm mạnh (2 s/góc) → tháo tuần tự, máy lượn (5–7 s) → vào sát chip → ráp lại + huy hiệu → ánh sáng QUAY THẬT → logo.

## Đọc số cho đúng
- `cat_dung_phach` phải so với `cat_dung_phach_ngau_nhien`: gần bằng nhau = mẫu không thật sự cắt theo phách.
- Chớp sáng/glitch dồn dập có thể bị đếm thành mối cắt; chuyển cảnh mờ chồng có thể bị bỏ sót, một cú máy liền ra rất ít mối cắt (đúng) → đối chiếu bảng khung.
- Nhạc trap/funk đảo phách: tốc độ đúng nhưng vị trí phách có thể lệch nửa nhịp; lệnh báo `phach_mo_ho` thì nghe trống đầu ô nhịp mà chốt tay.
- BPM có thể ra gấp đôi/một nửa. Đã kiểm: 5 nhịp tổng hợp 92–160 đúng cả, SUPERCAR đo 141; 15/15 mối cắt đúng trên clip ghép thử.
- Học nhịp và ngôn ngữ hình, không chép nguyên cảnh, nhạc, logo của mẫu. Nhạc vẫn mỗi clip một bài mới có giấy phép.

## Nhạc theo mẫu (học 22–23/12/2026)
- Anh nói "giống nhạc clip X" → đo so với chính file nhạc clip X (BPM, lượng bass, số cú đánh/giây ở drop), không chọn theo tên thể loại.
- Drop teaser cần hi-hat, kick, clap dày: đếm số cú đánh/giây trước khi giao.
- Kéo dài nhạc không phát lại nguyên ô nhịp có cú đánh nổi bật, nghe ra lặp ngay; dùng đuôi ngân dâng dần hoặc nối đúng phách ở đoạn khác, rồi đo độ giống giữa các đoạn 4 phách liền nhau.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe`; chạy trong thư mục skill này. Lưu dự án + bản xuất ở `D:\` theo thư mục anh nêu, không để trong repo.
- Luôn `--xem` vài mốc giây, MỞ ẢNH ra xem, sửa rồi mới xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut; mỗi lớp/cảnh/cụm chữ một file riêng.
- Số liệu phải đã xác nhận. Chữ "3M" = logo 3M thật. Chữ đỏ `#E11C28` chỉ để nhấn.
- Clip có MC + minh hoạ phim cách nhiệt vẫn theo luật cũ: không mũi tên, không tracking 3D, nền là hình thật đúng xe. Skill này không thay luật đó.
