---
name: 3d-cinematic
description: "Máy quay điện ảnh quanh sản phẩm 3D: đẩy vào, lùi ra, lướt ngang, vòng cung, cần cẩu, cận cảnh, đổi nét, dolly zoom; ghép nhiều cú máy, mối cắt tự bám phách nhạc, xuất từng cú riêng. Dùng khi người dùng nói '3d cinematic', 'camera điện ảnh', 'cú máy', 'góc quay điện ảnh 3D', 'teaser sản phẩm 3D'."
---

# Máy quay điện ảnh

```bash
<python> scripts/may_quay.py --cu can_canh,luot_ngang,vong_cung,day_vao:2 --dai 8 --nhac bai.mp3 --tu-giay 29 --tach-cu --ra phim.mp4
```
| Cú | Cảm giác | Dùng cho |
|---|---|---|
| `can_canh` | tò mò, chất liệu | mở clip, chi tiết |
| `luot_ngang` | trôi, sang | đường nét thân |
| `vong_cung` | khối, giá trị | giới thiệu trọn sản phẩm |
| `day_vao` | dồn sự chú ý | trước tên/thông số |
| `lui_ra` | hé lộ | từ chi tiết ra toàn cảnh |
| `can_cau` | hoành tráng | mở hoặc kết |
| `doi_net` | dẫn mắt sau → trước | chuyển ý |
| `dolly_zoom` | giật mình | 1 lần/clip, đúng cao trào |
| `he_sang` | bí ẩn → lộ diện | mở teaser: tối đen, dải sáng mảnh vẽ dần đường viền; cho ≥ 2,5 s, đặt trước drop |

- `--vo-kinh "Vỏ dẫn sáng"`: vỏ trong suốt sáng viền để khoe ruột (kiểu teaser điện thoại), 1–2 s là đủ.

- Mỗi cú 1,5–3 s, một ý; hai cú liền nhau đổi cỡ cảnh hoặc đổi hướng. `:2` = dài gấp đôi. `--nhac` dời mối cắt vào phách gần nhất.
- Cần nhịp theo clip mẫu → lấy danh sách cảnh từ `reference-learning ap-dung`.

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
