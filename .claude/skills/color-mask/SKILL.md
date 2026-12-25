---
name: color-mask
description: "Chỉnh màu riêng từng vùng chủ thể (xe, sản phẩm, kính, trời, nền, mặt MC): vẽ vùng elip/hộp/đa giác hoặc lọc theo dải màu, viền mềm, vùng tự bám theo chuyển động; xuất clip hoặc lớp trong suốt cho CapCut. Dùng khi người dùng nói 'color mask', 'power window', 'chỉnh riêng vùng', 'làm nổi xe', 'làm tối nền', 'chỉ chỉnh bầu trời', 'giữ màu đỏ còn lại trắng đen'."
---

# Chỉnh màu theo vùng

```bash
<python> scripts/vung_mau.py luoi <clip> --luc 3 --ra <gốc>               # lưới toạ độ 0..1
<python> scripts/vung_mau.py xem  <clip> --vung v.json --ra <gốc>         # gốc | vùng | sau, 4 mốc
<python> scripts/vung_mau.py lam  <clip> --vung v.json --ra <gốc> [--tu 2 --den 5]
<python> scripts/vung_mau.py lop  <clip> --vung v.json --ra <gốc>         # MOV trong suốt chỉ có vùng đã chỉnh, đặt chồng lên source gốc trong CapCut
```
- Mẫu `examples/xe_noi_nen_lui.json`; cú pháp ở đầu script. Toạ độ đọc ở giây `luc`, vùng bám tới và lùi từ đó (dời, xoay, phóng).
- Chỉ lọc theo màu (trời xanh, lá cây): không cần vẽ vùng, thêm khoá `"vung": {"hue":255,"rong":45}` ngay trong công thức, mang được vào LUT.
- `mem` .03–.08; vùng càng lớn viền càng mềm. Chênh trong/ngoài ≤ ~0,6 EV, quá là thấy quầng.
- Máy báo "bám yếu" (có người đi ngang, kính phản chiếu, nhoè mạnh) → cắt đoạn ở đó, đặt lại vùng. Mỗi lần chạy trên MỘT cảnh, không chạy qua mối cắt.
- Không dùng để giả hiệu quả sản phẩm (làm sáng vệt đèn, làm tối kính có phim).

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
