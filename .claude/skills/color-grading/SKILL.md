---
name: color-grading
description: "Chỉnh màu điện ảnh theo 10 look có sẵn (Auto365 tối, cinematic ấm, sang trọng, thể thao, thi công sạch, studio đen, đêm đèn pha, GLV tươi, phim lạnh, hoàng hôn), giữ màu da, giữ đỏ thương hiệu; xem bảng mọi look trên chính clip rồi chọn. Dùng khi người dùng nói 'color grading', 'grade màu', 'màu cinematic', 'màu điện ảnh', 'look', 'tông màu phim', 'lên màu'."
---

# Chỉnh màu điện ảnh

```bash
<python> scripts/chinh_mau.py ds
<python> scripts/chinh_mau.py xem <clip> --luc 3 --ra <gốc>               # bảng mọi look trên chính cảnh đó
<python> scripts/chinh_mau.py chinh <clip> --look sang_trong --dam .8 --truoc sua.json --ra <gốc> [--lut] [--xuat] [--prores]
<python> scripts/chinh_mau.py chinh <clip> --look the_thao --them '{"bao_hoa":0.95}' --ra <gốc>
```
| Việc | Look |
|---|---|
| clip MC sản phẩm, đèn | `auto365_toi` · xưởng, thi công: `thi_cong_sach` |
| highlight ngoài trời | `cinematic_am` · speed ramp, trap/phonk: `the_thao` |
| xe sang, PPF, nội thất da | `sang_trong` |
| teaser nền đen | `studio_den` · đường đêm: `dem_den_pha` |
| GLV | `glv_tuoi` · đoạn vấn đề, mưa: `phim_lanh` · kết ấm, gia đình: `hoang_hon` |

- Sửa màu gốc TRƯỚC, look SAU. Cả clip dùng một look chính; đổi look chỉ khi đổi hồi (vấn đề → giải pháp).
- `--dam` .6–.8 là vừa; 1 chỉ cho teaser. Look nằm ở `bo_look.json`; anh duyệt tông mới thì thêm vào đó.
- **Không grain** (anh chốt 02/12/2026), không phủ bụi/khói lên cận mặt lens. Quầng sáng, viền tối: `fx_pro.py` của edit-auto365.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
