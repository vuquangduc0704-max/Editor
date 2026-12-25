---
name: color-qc
description: "Kiểm tra chất lượng màu bản dựng trước khi giao: cháy trắng, mất vùng tối, ám màu, da MC lệch, hai cảnh liền nhau lệch tông, nhảy sáng, còn sót Log/HDR, thiếu nhãn màu; ra ĐẠT/CẦN SỬA theo mốc giờ + bảng cảnh. Dùng khi người dùng nói 'color qc', 'soát màu', 'kiểm tra màu trước khi xuất', 'màu đã ổn chưa'."
---

# Soát màu trước khi giao

```bash
<python> scripts/soat_mau.py <bản nháp.mp4…> --ra <gốc>                   # mã thoát 1 = có lỗi
```
- MỞ bảng cảnh (`_bang1.jpg`…) nhìn cả clip một lượt; máy chỉ chỉ chỗ, người quyết định.
- **LỖI** = phải sửa hoặc nói rõ lý do giữ: cháy > 18 % khung, ám màu toàn cảnh, da lệch > 10°, hai cảnh liền nhau lệch tông. **xem** = thường là cố ý.
- Lệch tông cố ý (nắng nóng → mát, ngày → đêm) thì bỏ qua và ghi lý do. Nền đen của khung chia, teaser bị tính là "vùng tối": bỏ qua.
- "Thiếu nhãn ma trận màu": file dựng từ RGB bằng ffmpeg mà không ghi BT.709 → đỏ/xanh hiện lệch trên trình phát HD. Xuất RGB → video phải có `zscale=matrix=709:range=limited` + nhãn bt709 (hàm `loc_ra`, `NHAN` trong `_mau/mau.py`).

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
