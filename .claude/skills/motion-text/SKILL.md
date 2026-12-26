---
name: motion-text
description: "Animation chữ nâng cao ra lớp trong suốt, đúng dấu tiếng Việt: trồi sau mặt nạ, nảy, gõ phím, giải mã, máy xèng cuộn số, nhoè thành nét, lật 3D, vẽ nét, gợn sóng, vệt sáng quét, biến hình chữ này thành chữ kia. Dùng khi người dùng nói 'motion text', 'animation chữ', 'chữ chuyển động', 'hiệu ứng chữ', 'chữ biến hình', 'kinetic typography'."
---

# Animation chữ nâng cao

```bash
<python> scripts/chu_dong.py chu.json --xem 0.3,0.8,2 --ra chu
<python> scripts/chu_dong.py chu.json --ra chu.mov
```
Mẫu 11 kiểu: `examples/11_kieu.json`. `*từ khoá*` = màu nhấn; `dong` là danh sách hàng (tối đa 2 hàng); `x`, `y`, `neo` l/m/r; `co` cỡ chữ (tự co cho vừa khung).
| Ý | Kiểu |
|---|---|
| thông điệp chính, sang | `truot`, `quet_sang` |
| số, công suất, nhiệt màu | `may_xeng` (cuộn liền mạch, đúng kiểu anh thích) |
| công nghệ | `giai_ma`, `viet_net` |
| năng động | `nay`, `lat` |
| cảm xúc, nhẹ | `no_net`, `song` |
| câu ngắn 3–6 từ giữa màn đen, xen kẽ với hình (teaser) | `chieu_sang` (font Bold, chữ thường; mẫu `examples/chieu_sang.json`) |
| câu hỏi, kể chuyện | `go` |
| trước → sau | `bien_hinh` (`tu` → `dong`; hai từ ngắn, chữ to) |

- 1–2 kiểu/clip, không trộn cả 12. Hiện ≥ 2,2 s (lệnh tự nhắc). Khe hàng 0,26 cao chữ tính theo hộp có dấu; bóng mềm đổ sau cùng, không lẹm.
- Chữ pop up quanh MC và phụ đề vẫn dùng bộ typo đã duyệt; dòng giới thiệu → `typo-lower-third`.

## Chữ trên clip có MC (học 23–26/12/2026)
- Chữ ÍT: chỉ tính năng/công dụng, tên sản phẩm hoặc mã, thông số, giá, dòng xe, địa chỉ. Không chạy chữ theo hết lời nói.
- Chọn chỗ theo khoảng trống từng cảnh (trái/phải/trên/dưới), dò mặt để không che người; không dồn hết vào giữa.
- Tô nhấn đúng từ khoá; các ý liệt kê ngang nhau dùng cùng một màu. Nhãn cảnh minh hoạ chỉ ghi "ẢNH MINH HOẠ", nguồn ghi trong báo cáo.
- Chữ và thẻ thông số luôn tách lớp khỏi source. Chữ nung sẵn hiệu ứng không đổi tốc độ trong CapCut: dựng lại đúng thời lượng mới.

## Luật chung
- `<python>` = `OpenMontage\.venv\Scripts\python.exe` trong repo Editor (bộ cài tạo sẵn); không có thì máy anh dùng `E:\ClipAi_venv\Scripts\python.exe`; chạy trong thư mục skill này. Lưu dự án + bản xuất ở `D:\` theo thư mục anh nêu, không để trong repo.
- Luôn `--xem` vài mốc giây, MỞ ẢNH ra xem, sửa rồi mới xuất cả clip. Gửi nháp → anh duyệt → mới đưa vào CapCut; mỗi lớp/cảnh/cụm chữ một file riêng.
- Số liệu phải đã xác nhận. Chữ "3M" = logo 3M thật. Chữ đỏ `#E11C28` chỉ để nhấn.
- Clip có MC + minh hoạ phim cách nhiệt vẫn theo luật cũ: không mũi tên, không tracking 3D, nền là hình thật đúng xe. Skill này không thay luật đó.
