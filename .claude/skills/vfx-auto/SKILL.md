---
name: vfx-auto
description: "Hiệu ứng ánh sáng, tia điện, khói, hạt sáng, tia lửa, vòng xung, loé ngang, vệt sáng quét, chùm đèn, bụi sáng — ra lớp trong suốt đặt lên clip sản phẩm/teaser. Dùng khi người dùng nói 'vfx', 'hiệu ứng ánh sáng', 'tia điện', 'khói', 'hạt', 'tia lửa', 'loé sáng', 'năng lượng'."
---

# VFX tự động

```bash
<python> scripts/hieu_ung.py fx.json --nen clip.mp4 --ra thu.mp4   # xem trên clip thật
<python> scripts/hieu_ung.py fx.json --ra fx.mov                   # trong suốt cho CapCut
```
Mẫu: `examples/bat_den.json` (điện tụ → nổ sáng → hạt bay). Tham số từng kiểu ở đầu `scripts/hieu_ung.py`; mọi kiểu có `t0`, `t1`, `mau`, `manh` (0–1).
## Hậu kỳ + tiếng (teaser, quảng cáo 3D)
```bash
<python> scripts/hau_ky.py hk.json --ra hinh.mp4 [--xem 1,4.2]   # va theo phách, vụt nhoè qua mối cắt, quầng sáng, hiệu ứng trước/SAU sản phẩm
<python> scripts/tieng.py t.json --ra sfx.wav [--tach thư_mục]  # vut, va, dang, dien, bat, kim, ap: tự tổng hợp, không vướng bản quyền
```
Mẫu: `examples/teaser_den.json` (hình) + `examples/teaser_den_tieng.json` (tiếng).
- **Khói và chùm sáng phải nằm sau sản phẩm**: chạy lại đúng lệnh `3d-*` thêm `--mat-na` (khung 960x540 là đủ, vài chục giây), khai trong `mat_na`, đặt `"lop":"sau"`.
- **Công thức cú drop**: 3 tia điện dồn nửa phách một → `dang` dứt đúng drop → `va` (chớp, rung, giật) + `vong_xung` + `tia_lua` + `vet_sang` + tiếng `va`, tất cả cùng một mốc.
- Mỗi mối cắt một `vut` + tiếng `vut`; `va` mạnh 1 chỉ dành cho drop, chỗ khác ≤ 0,7. Mỗi hình có tiếng đi cùng, tiếng hiệu ứng nhỏ hơn nhạc.
- **Bản giao render 3D thẳng 1920x1080** (`--khung 1920x1080 --mau 32`, ~3 s/khung trên RTX 4060), không phóng từ 720p; 720p chỉ để nháp và đặt mốc hiệu ứng (anh dặn 22/12/2026).
- Vùng đã sáng (chip LED, kính loá): soi khung lớn xem còn chi tiết không; cháy trắng thì hạ `vet_sang`/`loe`, đừng tăng `quang`.
- Chữ, nhãn chồng SAU bước hậu kỳ để không bị rung, nhoè.

- **Cách đặt toạ độ**: trích 1 khung clip, xem ảnh, đọc pixel điểm cần gắn (mép kính, đầu cực…) rồi ghi vào `x`, `y`, `tu`, `den`. Máy quay chạy thì chọn đoạn đứng yên hoặc hiệu ứng ≤ 0,5 s.
- **Nhịp**: `vong_xung` + `vet_sang` + `tia_lua` cùng một mốc = cú nhấn, đặt đúng phách mạnh; 1–3 cú/clip. `khoi`, `bui_sang` nền mỏng `manh` 0,3–0,6.
- Dùng cho teaser, highlight, sản phẩm studio. **Không** dùng `chum_den` hay `vet_sang` để làm sáng ảnh test đèn thật, ảnh trước/sau: đó là bằng chứng, phải giữ nguyên. Clip MC thông thường không thêm VFX nếu anh không yêu cầu.

## Tách lớp hiệu ứng vào CapCut (học 23–25/12/2026)
- **Lớp vụt/nhoè nung sẵn hình** nằm NGAY TRÊN track hình, dưới lớp Điều chỉnh màu; đặt cao hơn là giật màu ở mỗi mối cắt. Không đặt chung mối cắt với chuyển cảnh CapCut. Cảnh đổi zoom thì dựng lại hoặc bỏ lớp vụt cũ.
- **Lớp chớp/loé đều cả khung** = trắng phẳng, alpha đều. Không tính alpha theo hình nền: đổi zoom hoặc màu là lộ bóng hình cũ.
- **Quầng sáng**: màu tan dần về đen ở mép, không để mảng màu đặc ẩn dưới alpha rất thấp. Thử lệch alpha +6 % trên nền đen trước khi giao.
- Dựng xong so TỪNG KHUNG bản CapCut với bản đã duyệt. Tìm ra lỗi ở một lớp thì dò ngay mọi lớp làm cùng cách.
- Keyframe CapCut tính theo giờ trong file nguồn (điểm vào + giờ trong clip × tốc độ), không phải từ đầu clip.
- **Đoạn nhạc dồn trước drop**: cú máy ngắn dần theo phách 1 → 1/2 → 1/4, zoom và rung tăng dần; không để cảnh tĩnh.
- Không phủ hạt bụi/khói lên cận mặt lens. Xoá dây, vật thừa: lấy bề mặt thật từ khung khác, không lật/nhân bản/tô phẳng; soi 2x từng mép ở 4 mốc giờ.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe`; chạy trong thư mục skill này. Lưu dự án + bản xuất ở `D:\` theo thư mục anh nêu, không để trong repo.
- Luôn `--xem` vài mốc giây, MỞ ẢNH ra xem, sửa rồi mới xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut; mỗi lớp/cảnh/cụm chữ một file riêng.
- Số liệu phải đã xác nhận. Chữ "3M" = logo 3M thật. Chữ đỏ `#E11C28` chỉ để nhấn.
- Clip có MC + minh hoạ phim cách nhiệt vẫn theo luật cũ: không mũi tên, không tracking 3D, nền là hình thật đúng xe. Skill này không thay luật đó.
