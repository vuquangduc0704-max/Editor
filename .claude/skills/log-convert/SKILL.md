---
name: log-convert
description: "Nhận biết profile máy quay và chuyển Log/HLG sang Rec.709 đúng công thức hãng: S-Log2/3, V-Log, F-Log/2, N-Log, D-Log, Apple Log, LogC3, Canon Log/2/3, HLG; D-Log M qua LUT của DJI; từ chối áp lên clip đã là Rec.709. Dùng khi người dùng nói 'log', 'S-Log', 'D-Log', 'Apple Log', 'hình xám nhạt', 'chuyển Rec.709', 'HLG', 'HDR bị nhạt'."
---

# Log → Rec.709

```bash
<python> scripts/log_709.py nhan-biet <clip…>
<python> scripts/log_709.py chuyen <clip…> [--profile slog3] [--ev +.5] --ra <thư mục> [--lut] [--xuat]
<python> scripts/log_709.py chuyen dji.mp4 --lut-hang DLogM_to_709.cube --ra <thư mục> --xuat
<python> scripts/log_709.py ds
```
- **Luôn `nhan-biet` trước.** Sony ghi profile trong file nên chắc chắn; DJI thường chỉ gắn nhãn bt709. Máy báo NGHI LÀ LOG hoặc CHƯA RÕ → hỏi người quay, KHÔNG đoán.
- Các source Sony, DJI Pocket và iPhone đã dò ngày 25/12/2026 đều là Rec.709 sẵn: không cần bước này.
- D-Log M: DJI không công bố công thức, phải dùng LUT hãng đúng đời máy. HDR PQ chưa hỗ trợ.
- Bước này LUÔN đứng đầu chuỗi màu. Quay S-Log3 dư sáng +1..+2 → bù `--ev -1`.. trong lúc chuyển, không bù sau.
- Sửa công thức trong `../_mau/nen_log.py` → chạy `../_mau/kiem_tra.py` đối chiếu colour-science.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
