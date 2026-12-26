---
name: color-reference
description: "Học màu từ video hoặc hình ảnh tham chiếu, lưu thành look trong thư viện, áp lên clip khác với độ mạnh tuỳ chọn, so nháp với mẫu bằng số. Dùng khi người dùng gửi clip/ảnh mẫu và nói 'color reference', 'học màu', 'màu giống clip này', 'lấy tông màu này', 'copy màu'. Học nhịp dựng thì dùng reference-learning."
---

# Học màu từ mẫu

```bash
<python> scripts/hoc_mau_sac.py hoc <video/ảnh…> --ten <tên> --ra <gốc> [--tu 3 --den 9] [--nhan-xet "…"]
<python> scripts/hoc_mau_sac.py ds
<python> scripts/hoc_mau_sac.py ap-dung <clip> --mau <tên> --manh .65 --ra <gốc> [--truoc sua.json] [--lut] [--xuat]
<python> scripts/hoc_mau_sac.py so <nháp> --mau <tên>
```
1. `hoc` → MỞ `_mau.jpg` xem khung nào được lấy; mẫu nhiều bối cảnh thì tách bằng `--tu/--den`, mỗi bối cảnh một tên (`x_ngay`, `x_dem`). Ghi `--nhan-xet`.
2. `ap-dung` ở .5–.65 rồi tăng dần. Máy báo khác bối cảnh sáng/tối thì đừng ép: học mẫu cùng bối cảnh.
   Trộn cảnh ngày với cảnh đêm của cùng một phim sẽ ra tông trung bình xám đục, không giống cảnh nào (đã gặp 26/12/2026: `phim_ngan_ngay`, `phim_ngan_dem`).
3. Học được tông sáng, màu vùng tối/giữa/sáng, độ đậm. KHÔNG học được ánh sáng lúc quay, chỉnh theo vùng, hay cảnh đặt đèn.
   Nhiều cảnh nguồn khác ánh sáng thì dùng số đo của mẫu làm đích, chỉnh từng cảnh bằng `/color-grading` (`tung_canh.py`).
4. Mẫu mới → commit + push file số liệu trong `thu_vien/`; KHÔNG đưa khung hình của người khác vào repo.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
