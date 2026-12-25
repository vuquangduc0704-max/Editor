---
name: color-match
description: "Đồng bộ màu nhiều cảnh và nhiều máy quay (Sony, DJI Pocket, iPhone) theo một cảnh chuẩn: cân trắng, tông sáng, độ đậm; ra công thức/LUT riêng từng clip và bảng chuẩn | gốc | đã khớp. Dùng khi người dùng nói 'color match', 'khớp màu', 'đồng bộ màu', 'các cảnh lệch màu', 'màu hai máy khác nhau', 'shot match'."
---

# Khớp màu giữa các cảnh

```bash
<python> scripts/khop_mau.py do <clip…> --chuan <clip chuẩn>
<python> scripts/khop_mau.py khop <clip…> --chuan <clip chuẩn> --ra <thư mục> [--manh .8] [--lut] [--xuat]
<python> scripts/khop_mau.py khop may2.mp4 --chuan may1.mp4 --kieu cung-canh --ra <thư mục>
```
- **`khac-canh` (mặc định)**: khác nội dung → chỉ khớp cân trắng theo vùng xám + tông sáng, gần như không đổi độ đậm. An toàn.
- **`cung-canh`**: hai máy quay CÙNG một cảnh, hoặc cùng clip đã bị chỉnh khác. Dùng nhầm cho cảnh khác nội dung sẽ nhuộm màu.
- Chọn chuẩn = cảnh MC đẹp nhất, đã sửa màu (`--chuan-ct sua.json`); chỉ khớp trong cùng bối cảnh (ngoài trời với ngoài trời, xưởng với xưởng). Đừng khớp cảnh đêm với cảnh ngày.
- `--tu/--den`, `--chuan-tu/--chuan-den` khi clip đổi sáng giữa chừng. Khớp xong mới lên look chung.
- Máy báo "ít vùng xám" → kết quả kém tin, nhìn ảnh rồi hạ `--manh`.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
