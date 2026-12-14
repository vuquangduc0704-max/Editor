# Style Lower Third Typo — Auto365

Gói này dùng để học và làm lại style chữ lower third (chữ chạy ở phần dưới khung hình) của Auto365. Nội dung gói:

| Thư mục / file | Nội dung |
|---|---|
| `clips/` | 2 clip mẫu 21:9, 2520×1080, 50 fps, dài 13 s, xếp lưới 2×3 gồm 6 mẫu. Một clip nền tối, một clip nền sáng |
| `preview/` | Ảnh chụp mốc 6 s, lúc chữ đã đứng yên |
| `BANG_FONT.png` | Bảng font, vai trò từng font và bảng màu |
| `fonts/` | 7 file font đang dùng, kèm giấy phép OFL trong `fonts/licenses/` |
| `logos/` | Logo thật: `LOGO_AUTO365.png`, `LOGO_3M_PROSHOP.png` (nền trong suốt) |
| `source/lt_grid.py` | Mã dựng clip, đây là nguồn chuẩn: mọi thông số trong file này đều lấy từ đây |

---

## 1. Tinh thần chung

- **Tông màu:** đỏ, trắng, đen. Đỏ chỉ dùng để nhấn: từ khóa, gạch mảnh, chấm ngăn, neon. Phần lớn chữ là trắng (trên nền tối) hoặc đen (trên nền sáng).
- **Không đóng khung:** không hộp, không thẻ, không viền bao quanh. Chữ nằm thẳng trên cảnh. Chỉ dùng **gạch đỏ mảnh** (ngang hoặc dọc) làm điểm nhấn.
- **Tên thương hiệu luôn dùng logo thật**, không gõ chữ. Ví dụ dùng logo Auto365 thay cho chữ "AUTO365", logo 3M Pro Shop thay cho chữ "3M Pro Shop".
- **Chuyển động chậm và mượt.** Cảnh fade in 2 s rồi chữ mới bắt đầu hiện. Từng thành phần lần lượt hiện, nối tiếp nhau. Lúc giữ, cả cụm trôi rất nhẹ cho có cảm giác "sống". Khi ra, các thành phần rút đi theo thứ tự ngược lại.
- **Chữ không được đè lên nhau.** Chữ viết tay phải đặt riêng phía trên hoặc bên cạnh dòng chữ in. Đuôi chữ (g, y, p) không được cắt ngang dòng khác.
- **Tiếng Việt phải đủ dấu.** Chỉ chọn font có đủ glyph tiếng Việt (Ả Ọ Ừ Ẩ Ệ Ư Đ…).
- **Không bịa thông số.** Chữ tính năng như "Cản tia UV" hay "Không nhiễu sóng" chỉ là chữ minh hoạ. Khi dùng thật phải kiểm lại với thông tin sản phẩm.

## 2. Font và màu

Ảnh tổng hợp xem trong `BANG_FONT.png`.

| Font | Dùng cho |
|---|---|
| Be Vietnam Pro **Black** | Chữ to đậm: `MÁT`, `Ô TÔ MÁT HƠN`, `TRỤ SỞ CHÍNH` |
| Be Vietnam Pro **Bold** | Dòng phụ và chú thích viết IN HOA, giãn chữ +3 đến +5 px, độ đậm 85% |
| Lexend Exa, độ đậm 600 | Chữ rộng. Nền tối dùng **nét viền 2 px**, nền sáng dùng **chữ đặc đen** |
| Dancing Script, độ đậm 600 | Chữ viết tay **neon đỏ** |
| Allura | Chữ viết tay thanh lịch. **Tránh chữ "i"** vì dấu chấm của chữ i trông như dấu sắc ("Tinh" bị đọc thành "Tính") |
| Noto Serif Display, độ đậm 600, **nén ngang còn 78%** | Chữ serif hẹp đi kèm chữ viết tay |
| Playfair Display Italic | Tiêu đề nghiêng kiểu tạp chí (editorial) |

| Màu | Mã | Dùng cho |
|---|---|---|
| Đỏ brand | `#E11C28` | Từ khóa, gạch, chấm ngăn |
| Đỏ tối | `#961018` | Mép và bóng của khối đỏ |
| Trắng | `#FFFFFF` | Chữ trên nền tối |
| Đen chữ | `#16161A` | Chữ trên nền sáng |
| Neon ống | `#F63446` | Nét neon |
| Neon lõi | `#FFC8CC` | Lõi sáng bên trong nét neon |
| Glow | `#F01E30` blur σ10 · `#D71022` blur σ36 | 2 lớp quầng sáng của neon |

## 3. Kích thước và bố cục

Mỗi mẫu được dựng trên khung cao 1080 px (giống video 1080p), rồi thu nhỏ 1/2 để xếp vào ô lưới.

- Lề trái 120 px. Cụm chữ nằm ở vùng y ≈ 700–1000.
- Chữ to (Black): 92–150 px. Dòng phụ: 24–30 px. Logo trong dòng chú thích: cao 24–40 px. Logo làm chủ thể chính: cao khoảng 104 px.
- Tỉ lệ kiểu "Bold Stack" (theo mẫu *LIFE is just a GAME*):
  - Chữ to và chữ nhỏ đặt chung một baseline.
  - Chữ nhỏ tự co cỡ sao cho cả dòng vừa đúng độ rộng cột chữ (~880 px).

## 4. Nhịp thời gian (clip mẫu 13 s)

| Mốc | Diễn biến |
|---|---|
| 0 → 2,0 s | Cảnh fade in từ đen (sine in-out). Chưa có chữ |
| 2,0 s | Chữ bắt đầu vào. Các thành phần lệch nhau 0,2–0,5 s, mỗi thành phần mất 1,2–1,8 s |
| ~5 → 9,4 s | Giữ yên. Cả cụm trôi ngang +9 px trong 9 s (sine) |
| 9,4 → 10,8 s | Chữ ra, các thành phần lệch nhau 0,06–0,09 s |
| 11 → 13 s | Cảnh fade out về đen |

**Đường cong chuyển động (easing):**
- **Vào:** ease-out quint `1-(1-x)^5`. Lướt nhanh ở đầu rồi dừng thật êm. Đây là "chất" của style.
- **Ra:** ease-in cubic `x^3`.
- **Viết dần** (chữ viết tay, logo, tiêu đề): sine in-out `0.5-0.5cos(πx)`, quét trái → phải với mép mềm 110–180 px.
- **Chuyển động dưới 1 px:** dịch chuyển phải tính ở mức dưới pixel (warpAffine, nội suy bilinear). Nếu làm tròn theo pixel, chữ chạy chậm sẽ bị giật.

**Các kiểu hiện chữ đang dùng:**
1. **Trồi lên từ sau mặt nạ:** có một vùng che cố định ngay dưới baseline. Chữ đi lên từ dưới vùng che, quãng đường 1,25–1,5 lần chiều cao chữ hoa, độ đậm dùng `e^0.6`.
2. **Trượt ra từ sau mép:** chữ trượt sang phải 36–60 px. Phần chữ bị cắt ở một mép cố định (mép chữ phía trước, gạch đỏ hoặc vạch ngăn), nhìn như chữ chui ra từ sau mép đó.
3. **Từng chữ cái:** mỗi ký tự hiện lệch nhau 0,05–0,08 s, trồi 16–30 px, đồng thời khoảng cách giữa các chữ khép lại (giãn 5–11 px → 0).
4. **Viết dần:** quét mặt nạ trái → phải với mép mềm (ramp).
5. **Gạch mọc ra:** gạch ngang mọc từ trái, gạch dọc mọc từ tâm ra hai đầu.
6. **Neon:**
   - Nét neon viết dần trước.
   - Quầng sáng "nóng" dần lên trong khoảng 1,8 s sau đó.
   - Lúc giữ, neon "thở" ±5% ở 0,35 Hz.
   - Không chớp giật.

## 5. Sáu mẫu

| # | Tên | Nội dung | Chuyển động chính |
|---|---|---|---|
| 01 | Bold Stack | `TRẢI NGHIỆM PHIM CÁCH NHIỆT` / **MÁT** + `& CHỐNG TIA UV` / `CÙNG` + [logo 3M Pro Shop] | Dòng đầu trượt ra. MÁT trồi lên (0,25 s). Chữ nhỏ trượt ra từ sau chữ MÁT (0,8 s). CÙNG (1,3 s). Logo viết dần (1,5 s) |
| 02 | Neon Script | Neon đỏ *Mát lạnh* đặt **trên** chữ `CẢ MÙA HÈ`, không đè. Chú thích: gạch đỏ + logo 3M + vạch dọc + `PHIM CÁCH NHIỆT CRYSTALLINE` | Từng chữ cái hiện (lệch 0,08 s). Neon viết dần từ 0,9 s, kéo dài 2,2 s, sau đó glow nóng dần lên |
| 03 | Elegant Script | Chữ viết tay *Hoàn hảo* (Allura). Dòng serif hẹp `TỪNG CHI TIẾT` canh phải theo đuôi chữ viết tay. Gạch đỏ mảnh. `CHĂM SÓC XE · [logo Auto365]` | Chữ viết tay viết dần trong 2,6 s. Serif hiện từng chữ từ 1,05 s. Gạch đỏ mọc ra (1,9 s) |
| 04 | Red Keyword | [logo Auto365] / `Ô TÔ` trắng + `MÁT HƠN` đỏ / gạch đỏ dài bằng dòng chữ / `CẢN TIA UV · BẢO VỆ NỘI THẤT` | Hai cụm từ trồi lên lệch nhau 0,25 s. Gạch đỏ mọc ra (1,1 s). Chú thích (1,35 s) |
| 05 | Logo Divider | [logo Auto365 đầy đủ] │ vạch đỏ dọc │ `TRỤ SỞ CHÍNH` + địa chỉ | Logo viết dần trong 2 s. Vạch dọc mọc từ tâm (0,7 s). Chữ trượt ra từ sau vạch (1,0 s / 1,3 s) |
| 06 | Open Editorial | [logo 3M Pro Shop] / *Phim cách nhiệt Crystalline* (Playfair Italic) / 3 tính năng ngăn bằng chấm đỏ | Logo trượt vào. Tiêu đề viết dần (0,4 s → 2,6 s). Các tính năng hiện lần lượt, cách nhau 0,25 s |

## 6. Bóng đổ và độ đọc trên mọi nền

- **Nền tối:**
  - Chữ và logo màu trắng, có bóng đổ gồm 2 lớp: bóng lan rộng (blur σ9, đậm 0,62) và bóng sát chân chữ (σ2,2, đậm 0,42).
  - Bóng lệch xuống 4 px, độ đậm tổng 0,62.
  - Bóng chạy theo đúng chuyển động và mặt nạ của chữ.
  - Neon chỉ đổ bóng ở nét ống, quầng sáng thì không.
- **Nền sáng:**
  - **Chữ đổi sang đen `#16161A`.** Chữ rộng chuyển từ nét viền sang chữ đặc.
  - Logo: phần nét trắng đổi sang đen, bỏ lớp bóng xám có sẵn trong file logo, giữ nguyên phần đỏ.
  - Bóng đổ giảm còn rất nhẹ: độ đậm 0,20, lệch 3 px.
  - Thêm **mảng làm sáng dịu (scrim)** sau cụm chữ, độ mạnh 0,38. Mảng này hiện và tắt cùng chữ.
- **Gợi ý khi dùng thật:**
  - Xuất clip nền trong suốt (ProRes 4444) thành 2 bộ: **chữ trắng** cho cảnh tối, **chữ đen** cho cảnh sáng.
  - Có thể đo độ sáng phía sau vùng chữ ở từng cảnh rồi tự chọn bộ phù hợp.

## 7. Chạy lại mã nguồn

```bash
pip install numpy opencv-python pillow   # cần thêm ffmpeg trong PATH
python source/lt_grid.py preview 6.0     # ảnh soát -> preview/
python source/lt_grid.py 8               # render clip nền tối, 8 tiến trình
BG=light python source/lt_grid.py 8      # render bản nền sáng (chữ đen)
```

- Mỗi mẫu là một class `S1`…`S6`. Hàm `draw(buf, t)` của class vẽ đúng khung hình tại thời điểm `t`.
- Đổi chữ hoặc logo: sửa phần khai báo đầu class tương ứng.
- Đổi nhịp: sửa `T0` (lúc chữ vào), `TOUT` (lúc chữ ra), `DUR` (độ dài clip).

## 8. Đoạn prompt gợi ý cho AI khác

> Học style lower third trong 2 clip và bảng font kèm theo. Làm lower third mới cho [nội dung]. Yêu cầu:
> - Tông đỏ #E11C28 / trắng / đen.
> - Không đóng khung. Tên thương hiệu dùng logo thật.
> - Font và cỡ chữ đúng như HUONG_DAN_STYLE_TYPO.md.
> - Fade in 2 s rồi chữ mới vào. Chữ vào bằng ease-out quint, từng thành phần lệch nhau. Chuyển động dưới 1 px, chậm và mượt. 50 fps.
> - Chữ không đè nhau. Tiếng Việt đủ dấu.
> - Bản nền sáng thì chữ đen, bóng nhẹ.
