---
name: lut-creator
description: "Tạo và xuất LUT .cube 17/25/33/64/65 cho CapCut, Premiere, DaVinci Resolve: từ công thức màu, gộp nhiều LUT, suy LUT từ cặp ảnh trước/sau, đổi cỡ, soát lỗi gãy màu. Dùng khi người dùng nói 'tạo LUT', 'xuất LUT', 'file .cube', 'gộp LUT', 'lấy LUT từ ảnh', 'kiểm tra LUT'."
---

# Tạo LUT

```bash
<python> scripts/tao_lut.py tao sua.json look.json --ra x.cube --clip <clip>   # nhiều bước gộp thành một
<python> scripts/tao_lut.py gop a.cube b.cube --ra ab.cube
<python> scripts/tao_lut.py tu-anh truoc.png sau.png --ra x.cube               # cùng một khung hình, trước và sau khi chỉnh
<python> scripts/tao_lut.py doi x.cube --co 33 --ra y.cube
<python> scripts/tao_lut.py soat x.cube [--log]
```
- Cỡ 33 cho CapCut. CapCut PC: Điều chỉnh → LUT → nhập file; em chưa nhập được bằng CapCut MCP nên anh tự nhập, giao file kèm tên look.
- `soat` phải ĐẠT mới giao. "Gãy màu" → giảm độ mạnh công thức rồi tạo lại.
- `tu-anh`: học màu anh chỉnh tay trong CapCut → xuất 1 khung trước, 1 khung sau, cùng cỡ. Máy báo sai số trên điểm chưa học; lớn = màu chỉnh theo vùng hoặc hai ảnh lệch khung. Màu không có trong ảnh chỉ là suy đoán → chọn khung nhiều màu.
- LUT không mang được: chỉnh theo vùng, bám mặt, cứu vùng 100–109 %. LUT cho Log (tạo từ `/log-convert --lut`) không dùng cho clip Rec.709.
- LUT mua hoặc tải về: không đưa vào repo.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
