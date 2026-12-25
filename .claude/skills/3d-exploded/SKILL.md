---
name: 3d-exploded
description: "Tách rời từng linh kiện sản phẩm 3D (exploded view) có nhãn tiếng Việt và đường dẫn mảnh, tuỳ chọn ráp lại, khung ngang hoặc dọc, nhãn tách lớp riêng cho CapCut. Dùng khi người dùng nói '3d exploded', 'tách rời linh kiện', 'bung linh kiện', 'cấu tạo bên trong', 'nổ tung sản phẩm'."
---

# Tách rời linh kiện

```bash
<python> scripts/tach_roi.py --dai 6 --ra tach.mp4
<python> scripts/tach_roi.py --mau-vat sp.glb --khung 1080x1920 --nhan ten.json --tach-nhan --ra tach.mp4   # + tach_nhan.mov
```
`--nhan co|khong|ten.json` (`{"Object_3":"CHIP LED","Vis_1":""}`: đổi tên / ẩn) · `--lap-lai` ráp lại ở cuối · `--huong x|y|z|toa` · `--khe .34` · `--phuong`, `--cao` góc máy.
- **Kiểu quảng cáo đèn (học từ BULBTEK 22/12/2026)**: `--tuan-tu` = món ngoài cùng ra trước, lần lượt, máy lượn từ chính diện sang bên; `--can-vao "Chip LED"` = tách xong nhãn rút đi, máy bay vào sát món đó (cho ≥ 6 s); thêm `--bat-den` = chip LED của den_bi chớp rồi bật sáng khi máy tới nơi. `--lap-lai` tự rút nhãn trước khi ráp; không dùng chung với `--can-vao`. `--vo-kinh "tên"` = vỏ trong.
- File 3D phải có **mỗi linh kiện là một nhánh riêng**; một khối liền thì không tách được (lệnh báo ngay). Tên linh kiện lấy từ file → luôn đổi sang tiếng Việt bằng `--nhan`.
- Khe chia theo kích thước thật từng món nên không chồng nhau; khung dọc tự dựng trục đứng. Tối đa ~10 nhãn, nhiều hơn thì ẩn ốc vít.
- Tên linh kiện + thứ tự lắp phải đúng sản phẩm thật: hỏi anh hoặc đối chiếu tài liệu hãng, không đoán.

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
