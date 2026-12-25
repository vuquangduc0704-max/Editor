---
name: 3d-explain
description: "Mô phỏng nguyên lý hoạt động bằng 3D mặt cắt: đường đi tia sáng đèn bi cốt/pha (dò tia thật qua chóa, màn chắn, thấu kính) và tản nhiệt (nhiệt lan, gió quạt mang nhiệt ra). Dùng khi người dùng nói '3d explain', 'nguyên lý hoạt động', 'mô phỏng', 'cơ chế', 'vì sao đèn bi có đường cắt', 'tản nhiệt hoạt động thế nào'."
---

# Mô phỏng nguyên lý

```bash
<python> scripts/nguyen_ly.py --loai cos_pha --dai 8 --moc-bat 1.0 --moc-pha 4.4 --ra cot_pha.mp4
<python> scripts/nguyen_ly.py --loai tan_nhiet --dai 6 --tieu-de "NHIỆT ĐI TỪ CHIP LED RA CÁNH NHÔM" --ra tan_nhiet.mp4
```
- `--moc-bat`, `--moc-pha` = giây MC đọc tới chữ đó. `--tieu-de "CỐT|PHA"` hoặc `khong`. `--tach-nhan` tách chữ ra MOV riêng. Khung 16:9 hợp nhất (chùm tia dài).
- **cos_pha đúng vật lý hình học**: LED ở tiêu điểm 1 của elip, hội tụ tại màn chắn (tiêu điểm 2), thấu kính đảo ảnh nên che nửa dưới = mất tia đi lên. Lệnh in `cos_doc_lon_nhat` phải ≤ 0.
- **tan_nhiet là minh hoạ định tính**, màu không phải nhiệt độ đo → không gắn số °C.
- Dòng chuyển động thể hiện bằng tia chạy và hạt chạy, không mũi tên. Bi LED đời mới có nhiều chip/chóa: nói "nguyên lý chung", không nói "cấu tạo của mã X".
- Cơ chế khác (turbo, phanh, lớp phim…): viết thêm hàm cảnh trong `../_xuong/canh3d.py`, đúng nguyên lý có nguồn, soát bằng `--xem`.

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
