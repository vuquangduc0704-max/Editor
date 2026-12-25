---
name: 3d-product
description: "Dựng sản phẩm xoay 360° lặp liền vòng và cảnh quảng cáo sản phẩm bằng Blender (RTX): studio tối viền sáng hoặc nền sáng, sàn phản chiếu, nền trong suốt cho CapCut; nhận file 3D .glb/.obj/.fbx/.stl hoặc ảnh sản phẩm (2,5D). Dùng khi người dùng nói '3d product', 'xoay 360', 'sản phẩm xoay', 'quảng cáo sản phẩm 3D', 'packshot', 'bàn xoay'."
---

# Sản phẩm 3D xoay 360°

```bash
<python> scripts/xoay.py --mau-vat sp.glb --dai 6 --ra xoay.mp4                      # xoay 1 vòng, khung cuối nối liền khung đầu
<python> scripts/xoay.py --mau-vat sp.glb --nen trong --khung 1080x1920 --ra xoay.mov
<python> scripts/xoay.py --mau-vat anh.jpg --cat 0,0.2,1,1 --dai 5 --ra sp.mp4        # ảnh: tự tách nền trắng, bỏ logo góc ảnh
```
`--vong 1` số vòng (số nguyên mới lặp liền) · `--goc-dau -35` · `--cao 12` độ cao máy · `--day .6` độ lớn trong khung.
- Ảnh chỉ nghiêng ±9° vì không có mặt sau; muốn xoay thật phải có file 3D. Hộp có mặt trắng trên nền trắng tách hay mất mép → xin PNG đã tách nền.
- **Mạch quảng cáo 12–15 s**: cận chi tiết (`3d-cinematic` can_canh) → xoay 360° → tách rời (`3d-exploded`) → thông số (`motion-graphics` the_so) → logo. Nhạc theo luật mỗi clip một bài mới, cắt đúng phách.

## Tham số chung 4 skill 3d-*
`--mau-vat den_bi | file.glb/.gltf/.obj/.fbx/.stl` · `--dai` giây · `--fps` · `--khung 1920x1080|1080x1920` · `--nen toi|sang|trong` (trong → `.mov` ProRes 4444 cho CapCut) · `--mau 16|32|96` (nháp | thường | giao kính, kim loại) · `--xem 0,2.5,4` (ảnh soát) · `--xoay-dau <độ>` (quay mặt trước mô hình về máy).
- **Mô hình**: `den_bi` là mẫu đèn bi LED tự dựng, KHÔNG phải sản phẩm nào của AES/3M → chỉ dùng minh hoạ nguyên lý chung, ghi "Hình minh hoạ". Quảng cáo đúng mã thì xin anh file 3D của hãng (.step/.skp → xuất lại .glb); không có thì quay thật hoặc dùng ảnh tách nền.
- Mặt trước mô hình phải quay về −Y; sai thì thêm `--xoay-dau 180` (hoặc 90, −90), kiểm bằng `--xem`.
- Đo thật RTX 4060: 1080p 32 mẫu ~3 s/khung (clip 6 s 30 fps khoảng 9 phút), 720p 24 mẫu ~1,2 s/khung: chạy nền và báo anh trước. Render nháp ở 1280x720 `--mau 16`.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe`; chạy trong thư mục skill này. Lưu dự án + bản xuất ở `D:\` theo thư mục anh nêu, không để trong repo.
- Luôn `--xem` vài mốc giây, MỞ ẢNH ra xem, sửa rồi mới xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut; mỗi lớp/cảnh/cụm chữ một file riêng.
- Số liệu phải đã xác nhận. Chữ "3M" = logo 3M thật. Chữ đỏ `#E11C28` chỉ để nhấn.
- Clip có MC + minh hoạ phim cách nhiệt vẫn theo luật cũ: không mũi tên, không tracking 3D, nền là hình thật đúng xe. Skill này không thay luật đó.
