---
name: typo-lower-third
description: Lower third typo Auto365 — 6 kiểu chữ chạy phần dưới khung (Bold Stack, Neon Script, Elegant Script, Red Keyword, Logo Divider, Open Editorial), tông đỏ #E11C28/trắng/đen, không đóng khung, tên thương hiệu dùng logo thật, chuyển động ease-out quint chậm mượt dưới 1 px, 50 fps. Xuất lớp chữ TRONG SUỐT (ProRes 4444) với chữ tuỳ ý, khung ngang 16:9 hoặc dọc 9:16, bộ chữ trắng (cảnh tối) và chữ đen (cảnh sáng). Dùng khi người dùng nói 'lower third', 'typo design', 'chữ giới thiệu', 'tên thương hiệu/địa chỉ/tên sản phẩm dưới khung', 'chữ neon', 'chữ viết tay', hoặc dựng clip cần dòng giới thiệu kiểu Auto365.
---

# Typo lower third Auto365

Học từ gói `TYPO DESIGN` anh gửi 14/12/2026 (2 clip mẫu 2×3, bảng font, 7 font OFL, 2 logo, mã `lt_grid.py`).
Chi tiết gốc: `references/HUONG_DAN_STYLE_TYPO.md`, ảnh mẫu: `preview/NenToi_6s.png`, `preview/NenSang_6s.png`, `preview/BANG_FONT.png`.

## Luật (giữ đúng tinh thần mẫu)
- Đỏ `#E11C28` chỉ để nhấn (từ khoá, gạch mảnh, chấm ngăn, neon); chữ chính trắng (nền tối) / đen `#16161A` (nền sáng).
- **Không hộp, không thẻ, không viền bao.** Chỉ gạch đỏ mảnh.
- **Tên thương hiệu = logo thật** (`logos/LOGO_AUTO365.png`, `logos/LOGO_3M_PROSHOP.png`), không gõ "AUTO365", "3M".
- Chữ vào ease-out quint, từng thành phần lệch 0,2–0,5 s; giữ thì trôi +9 px; ra ease-in cubic lệch 0,06–0,09 s. Không chớp giật.
- Chữ không đè nhau; viết tay đặt trên/cạnh chữ in. Allura tránh chữ "i" (chấm giống dấu sắc).
- Tiếng Việt đủ dấu (chỉ dùng 7 font trong `fonts/`). Không bịa thông số — chữ tính năng phải đúng thông tin sản phẩm.
- Cảnh sáng → bộ chữ đen (`--nen sang`); cảnh tối → chữ trắng. Đo độ sáng vùng sau chữ để chọn.

## Chọn kiểu
| # | Kiểu | Hợp với |
|---|---|---|
| 1 | Bold Stack | lợi ích chính 1 từ to + phụ ("MÁT & CHỐNG TIA UV / CÙNG [3M]") |
| 2 | Neon Script | cảm xúc, mùa, đêm ("Mát lạnh / CẢ MÙA HÈ") |
| 3 | Elegant Script | chăm sóc, sang trọng, chi tiết ("Hoàn hảo / TỪNG CHI TIẾT") |
| 4 | Red Keyword | thông điệp chính có từ khoá đỏ ("Ô TÔ **MÁT HƠN**") |
| 5 | Logo Divider | giới thiệu chi nhánh, địa chỉ, người nói |
| 6 | Open Editorial | tên sản phẩm + 3 tính năng chấm đỏ |

## Xuất lớp chữ
```bash
# python: OpenMontage\.venv\Scripts\python.exe trong repo; máy anh: E:\ClipAi_venv\Scripts\python.exe
python scripts/lower_third.py --kieu 4 --nd nd.json --dai 6 --khung 1920x1080 --nen toi --out lt.mov
python scripts/lower_third.py --kieu 4 --nd nd.json --khung 1080x1920 --xem 4      # ảnh soát trước
```
- `nd.json` theo kiểu: xem đầu file `lower_third.py` (vd. kiểu 4: `{"logo":"auto365","chu_trang":"Ô TÔ","chu_do":"MÁT HƠN","chu_thich":"CẢN TIA UV   ·   BẢO VỆ NỘI THẤT"}`).
- Chữ vào từ 0 s, ra lúc `dai-1,6` s. Khung dọc: cụm chữ tự đặt y≈1180–1480 (né nút TikTok/Reels), lề 90; chỉnh `--x`, `--dy`.
- Chữ quá dài tự co cho vừa khung. Xuất ~18 s máy cho 1 s clip (1 tiến trình) — chạy song song nhiều lớp nếu cần.
- Đưa vào CapCut: mỗi lower third = 1 MOV trên track chữ riêng (luật tách lớp của anh).
- `scripts/lt_grid.py` = mã gốc của mẫu (lưới 2×3): `python scripts/lt_grid.py preview 6.0` để xem lại mẫu chuẩn.

## Đã kiểm
- 6 kiểu dựng lại khớp ảnh mẫu; khung dọc 1080×1920 và nền sáng đúng; MOV ProRes 4444 có alpha, ghép lên nền trùng ảnh soát (lệch TB 1/255).
