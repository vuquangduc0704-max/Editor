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

## Đọc số cho đúng
- `cat_dung_phach` phải so với `cat_dung_phach_ngau_nhien`: gần bằng nhau = mẫu không thật sự cắt theo phách.
- Chớp sáng/glitch dồn dập có thể bị đếm thành mối cắt; chuyển cảnh mờ chồng có thể bị bỏ sót → đối chiếu bảng khung.
- BPM có thể ra gấp đôi/một nửa. Đã kiểm: 5 nhịp tổng hợp 92–160 đúng cả, SUPERCAR đo 141; 15/15 mối cắt đúng trên clip ghép thử.
- Học nhịp và ngôn ngữ hình, không chép nguyên cảnh, nhạc, logo của mẫu. Nhạc vẫn mỗi clip một bài mới có giấy phép.

## Luật chung
- `<python>` máy anh = `D:\Clip Ai\.venv\Scripts\python.exe`; chạy trong thư mục skill này. Lưu dự án + bản xuất ở `D:\` theo thư mục anh nêu, không để trong repo.
- Luôn `--xem` vài mốc giây, MỞ ẢNH ra xem, sửa rồi mới xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut; mỗi lớp/cảnh/cụm chữ một file riêng.
- Số liệu phải đã xác nhận. Chữ "3M" = logo 3M thật. Chữ đỏ `#E11C28` chỉ để nhấn.
- Clip có MC + minh hoạ phim cách nhiệt vẫn theo luật cũ: không mũi tên, không tracking 3D, nền là hình thật đúng xe. Skill này không thay luật đó.
