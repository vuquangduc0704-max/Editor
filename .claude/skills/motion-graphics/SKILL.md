---
name: motion-graphics
description: "Đồ hoạ chuyển động chuyên nghiệp ra lớp trong suốt: số đếm, vòng phần trăm, biểu đồ cột/đường, so sánh trước–sau, danh sách bước theo lời đọc, thẻ thông số, logo xuất hiện, dải chuyển cảnh, nền động. Dùng khi người dùng nói 'motion graphics', 'đồ hoạ chuyển động', 'số chạy', 'biểu đồ động', 'thẻ thông số', 'logo intro', 'chuyển cảnh đồ hoạ'."
---

# Đồ hoạ chuyển động

```bash
<python> scripts/do_hoa.py dh.json --xem 0.5,1.5,3 --ra dh
<python> scripts/do_hoa.py dh.json --ra dh.mov                    # trong suốt cho CapCut
<python> scripts/do_hoa.py dh.json --nen clip.mp4 --ra xem.mp4    # ghép thử lên clip
```
Mẫu quảng cáo đèn: `examples/quang_cao_den.json`. Mẫu đủ loại: `examples/thong_so.json` (sửa `"LOGO"` thành đường dẫn logo). Tham số từng loại ở đầu `scripts/do_hoa.py`.
| Lời nói | Loại |
|---|---|
| một con số "đinh" | `so_dem` / `vong` |
| hơn kém nhau | `so_sanh` (2 bên), `cot` (nhiều bên) |
| tăng giảm theo thời gian | `duong` |
| các bước | `danh_sach` với `moc` = giây MC đọc từng bước |
| bộ thông số | `the_so` |
| mã sản phẩm + thông số trên cảnh 3D | `thanh_ma` (phóng vào có nhoè ngang) |
| 3–5 điểm mạnh ngắn | `huy_hieu` (ô vuông, dọc mép phải) |
| tổng kết tính năng cuối clip | `bento` (lưới ô, có ô ảnh) |
| đổi chương / kết | `chuyen` (mối cắt ở giữa t0–t1), `logo` |

- Một màn một ý, đứng yên ≥ 1,2 s sau khi vào xong. Cột/thanh luôn bắt đầu từ 0, không phóng đại chênh lệch. Có `nguon` khi nêu số.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe`; chạy trong thư mục skill này. Lưu dự án + bản xuất ở `D:\` theo thư mục anh nêu, không để trong repo.
- Luôn `--xem` vài mốc giây, MỞ ẢNH ra xem, sửa rồi mới xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut; mỗi lớp/cảnh/cụm chữ một file riêng.
- Số liệu phải đã xác nhận. Chữ "3M" = logo 3M thật. Chữ đỏ `#E11C28` chỉ để nhấn.
- Clip có MC + minh hoạ phim cách nhiệt vẫn theo luật cũ: không mũi tên, không tracking 3D, nền là hình thật đúng xe. Skill này không thay luật đó.
