---
name: skin-tone
description: "Xử lý màu da MC tự nhiên: đo da theo khuôn mặt trên vectorscope, gỡ da ngả xanh/đỏ/vàng, quá đậm, nhợt hoặc tối, không đổi nước da, không đụng môi, logo đỏ; có chế độ chỉ chỉnh vùng mặt bám theo MC. Dùng khi người dùng nói 'skin tone', 'màu da', 'da MC bị vàng/đỏ/xanh/tái', 'mặt tối'."
---

# Màu da MC

```bash
<python> scripts/mau_da.py do <clip…>
<python> scripts/mau_da.py chinh <clip> [--truoc sua.json] --ra <gốc> [--lut] [--xuat]
<python> scripts/mau_da.py chinh <clip> --theo-mat --xuat --ra <gốc>      # chỉ vùng mặt, bám theo MC
```
- Đường tông da = 123° trên vectorscope, cho phép ±4°. Trong dải thì máy để nguyên; ngoài dải chỉ kéo về mép dải.
- **Không làm trắng da, không bóp mặt, không làm mịn.** Chỉ gỡ ám màu để đúng nước da thật.
- Cả hình cùng ám → sửa bằng `/color-correction` trước rồi `do` lại; đa số da sẽ tự đúng.
- Cảnh có ghế da nâu, gỗ, đất cùng tông với da → bắt buộc `--theo-mat`. Xem `_mat.jpg` soi mặt phóng to.
- MC mặt nhỏ hơn ~4 % chiều cao khung hoặc quay lưng thì máy báo không thấy mặt và không chỉnh.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
