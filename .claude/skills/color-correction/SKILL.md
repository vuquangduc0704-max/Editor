---
name: color-correction
description: "Sửa màu gốc trước khi làm đẹp: cân bằng trắng, phơi sáng, chân đen, gỡ ám màu, lấy lại chi tiết trắng ở vùng 100–109 % của máy Sony; ra công thức, LUT .cube hoặc clip đã sửa. Dùng khi người dùng nói 'color correction', 'cân bằng trắng', 'ám vàng/xanh/hồng', 'sáng quá/tối quá', 'phơi sáng', 'sửa màu', 'màu bị sai', 'khử tím', 'ám tím trên kính'."
---

# Sửa màu gốc

```bash
<python> scripts/sua_mau.py do <clip…>                                   # chỉ đo, kèm lý do
<python> scripts/sua_mau.py chinh <clip> --ra <gốc> [--lut] [--xuat]
<python> scripts/sua_mau.py chinh <clip> --diem .60,.80,.08,.08 --luc 3 --ra <gốc>   # chỉ vùng xám/trắng thật: x,y,rộng,cao 0..1
```
- **Có điểm trung tính thì luôn dùng `--diem`** (mặt đường, tường xám, áo trắng còn chi tiết): thử với ám màu biết trước, gỡ sạch gấp đôi so với tự đoán. Lấy toạ độ bằng `/color-mask luoi`.
- Tự đoán chỉ tin khi `độ tin` ≥ 0,35; thấp hơn máy không tự sửa. Xe hoặc tường màu nhạt (be, xanh nhạt) đánh lừa được phép đo, phải nhìn ảnh.
- Cảnh đêm: máy cố ý không động vào trắng và phơi sáng. Xe trắng, tường trắng làm số đo cao: chỉ hạ sáng khi dư rõ.
- `--ev` chỉnh tay, `--khong-wb`, `--giu-den` tắt từng phần. Vùng 100–109 % chỉ cứu được khi xuất clip bằng lệnh này; file `.cube` cho CapCut không mang được phần đó.
- Cháy trắng thật thì không cứu được: báo anh.

## Khử ám tím ở xe đen, kính phản chiếu trời (26/12/2026)
```bash
<python> scripts/khu_tim.py xem <clip…> --luc 2 --ra <gốc>        # gốc | khử tím, mở ra xem trước
<python> scripts/khu_tim.py lam <clip…> --ra <thư mục mới>        # cùng số khung, fps, tiếng
<python> scripts/khu_tim.py lut --ra khu_tim.cube
```
- Dùng khi kính hoặc sơn đen ngoài trời ngả tím lavender mà cân trắng làm lệch cả hình. Chỉ kéo dải tím về xám, giữ độ sáng; đỏ, da, trời xanh, lá không đổi.
- Không áp lên cảnh đêm, đèn, studio, nội thất, xe hoặc vật thật sự màu tím. Clip SDR Rec.709; Log/HDR chuyển trước.
- Project CapCut anh đã chỉnh tay và anh yêu cầu sửa màu: làm file nguồn đã chỉnh cùng độ dài rồi chỉ đổi đường dẫn, không đụng thông số clip.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe` (cần numpy, opencv, Pillow, ffmpeg). Chạy trong thư mục skill này. File ra để ở thư mục dự án của clip, không để trong repo; không bao giờ ghi đè source.
- Luôn MỞ ảnh `_soat.jpg` / bảng ra xem trước khi xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut. **Không tự áp màu vào project CapCut**; anh nói "giữ màu gốc, anh tự chỉnh" thì chỉ đưa file `.cube` hoặc không làm gì.
- **Cảnh bằng chứng** (vệt sáng đèn, nhiệt màu 5000K/5500K, trước | sau, độ tối phim): không cân trắng tự động, không look, không khớp màu. Nếu buộc phải chỉnh thì hai bên dùng CHUNG một công thức.
- Đỏ thương hiệu (logo 3M, chữ Auto365) phải còn đúng đỏ. Chữ, logo, đồ hoạ chồng SAU bước màu.
- Thứ tự chuẩn: `/log-convert` (nếu là Log) → `/color-correction` → `/color-match` → `/skin-tone` → `/color-grading` hoặc `/color-reference` → `/color-mask` → `/color-qc`. Nối bước bằng `--truoc <công thức.json>`; khoá công thức ở đầu `../_mau/mau.py`.
