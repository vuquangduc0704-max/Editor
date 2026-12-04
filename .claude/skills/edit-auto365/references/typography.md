# Typography "kinetic hook title" (học 04/12/2026)

Nguồn học: mẫu anh gửi `D:\Teaser AES Turbo BM DLB\Typo\63053674.mp4` (preview gói "Vertical Kinetic Hook Titles",
20 s 1080p, 8 khối chữ dọc). Chỉ học **ngôn ngữ thiết kế**; không chép chữ, hình hay nhạc của mẫu.
Code: `scripts/typo_hook.py` (`python typo_hook.py --demo <thư mục>` → sheet 8 kiểu + clip demo).
**Bổ sung** cho hệ chữ Auto365 đang có (`e365.Word` Anton/Playfair, pill3m, fxtext), **không thay thế**.

## 1. Mẫu làm gì (phân tích)
- **Một khối = một câu hook 3–6 dòng xếp tầng, căn giữa**, đọc trong ~1 s. Mỗi dòng một vai, cỡ chữ chênh nhau mạnh
  (dòng phụ ≈ 1/3–1/4 dòng chính) → mắt bắt ngay từ "đinh".
- **Phối 4–5 họ chữ trong một khối**, mỗi họ một vai:
  | Vai | Mẫu | Font skill (đủ dấu tiếng Việt) |
  |---|---|---|
  | chữ chính rất to | condensed heavy (JUDGE, NO, PEOPLE) | Anton (`big`) |
  | chữ mở/nối nhỏ | condensed **nghiêng** viết hoa (TOO SLOW, BEFOR THEY) | Barlow Condensed ExtraBold Italic (`kick`) |
  | nhấn kiểu tạp chí | serif nghiêng đậm (Captions, ON HOOK, INSTANTLY) | Playfair Display Black Italic (`serif`) |
  | chốt cảm xúc | chữ viết tay gradient (you., Feel.) | Pacifico (`script`) |
  | chữ giãn ký tự | sans nhỏ giãn rộng (F O C U S, N O T) | Be Vietnam Pro Black (`space`) |
- **Lớp trang trí đồ hoạ**: hộp màu chứa chữ (MESSAGE), **sticker nghiêng ĐÈ góc** chữ khác (Clear, BEFORE IT BEGINS,
  KEEP IT SIMPLE), **vòng elip vẽ tay** (Rule #1, NO RESULT, vòng đôi quanh JUDGE), nét gạch chân cong (TIME, TOO SLOW),
  **số đếm lên** (GAME IS WON 4 → 99 %), chip nhỏ cuối khối (KEEP MINDSET IN, START FASTER).
- **Bề mặt**: vân chấm halftone nhẹ ở nửa trên chữ to, gradient dọc ở chữ màu, bóng đổ mềm. Không viền dày.
- **Màu**: trắng là chủ đạo + 1 màu nhấn mỗi khối (vàng chanh / tím hồng / đỏ), chữ tối trên sticker sáng.
- **Chuyển động** (đếm khung ở 8 fps):
  - phần tử vào **so le ~3–5 khung** (0,1–0,15 s), cả khối hiện xong trong ~0,6–0,9 s, rồi đứng yên;
  - chữ to **trồi lên qua mặt nạ** hoặc **lao ngang có nhoè chuyển động** + vượt nhẹ (PEOPLE, KINETIC HOOK, TITLES);
  - hộp màu **quét ngang** rồi chữ trồi trong hộp; sticker **bật nảy + xoay về góc**; vòng/nét **vẽ dần** (trim path);
    chữ viết tay **viết dần trái → phải**; số **đếm lên** rồi nảy nhẹ khi chạm số cuối;
  - cả khối **đẩy chậm vào** (~3 %) khi đứng; ra bằng thu nhỏ + mờ nhanh (~0,3 s).
  - chuyển cảnh giữa các khối bằng mặt nạ hình (sao, hoa, tròn) **có viền phát sáng tách màu** → Auto365 KHÔNG dùng (xem mục 3).

## 2. Cách dùng trong clip Auto365
```python
import typo_hook as T          # chép scripts/typo_hook.py vào work/ hoặc sys.path tới scripts/
c = T.Card([T.kick("CHẶN TIA"), T.big("UV"), T.tag("lên tới", on=1, at="tr", angle=6),
            T.num(99, "%"), T.box("THÔNG SỐ HÃNG", alt=True, face="cond", size=46)],
           t_in=12.4, t_out=14.6, cx=0.5, cy=0.42, palette="auto365")
assert not c.check(1080, 1920)                     # tràn vùng an toàn / dòng dính sát
T.render([c], "work/typo/uv.mov", W=1080, H=1920, fps=30)        # ProRes 4444 trong suốt → track CHỮ CapCut
T.render([c], "work/typo/uv_prev.mp4", W=1080, H=1920, bg="work/frame_1240.jpg")   # xem thử trên khung thật
```
- Phần tử: `kick` · `big(accent=True)` · `cond` · `serif` · `script` · `space` · `box(alt=, face=, angle=)` ·
  `tag(on=<chỉ số>, at="br|bl|tr|tl|mid", angle=)` · `circle(face=, double=)` · `num(value, unit)`.
  Tuỳ chọn chung: `size` (theo khung thiết kế cạnh ngắn 1080), `color`, `anim="rise|left|right|pop|wipe|fade"`,
  `underline=True`, `delay`, `dx/dy`. Khối: `ring=True`, `stagger`, `gap`, `push`, `palette`, `maxw`, `align`.
- Bảng màu: **`auto365` mặc định** (trắng / đỏ `#E22028` / đen, sticker trắng chữ đen, hộp phụ trắng chữ đỏ);
  `glv` (title vàng, keyword xanh dương); `neon` (đúng tinh thần mẫu: vàng chanh + tím hồng). **Anh duyệt cả 8 kiểu + 3 bảng màu (04/12/2026): em tự chọn linh hoạt theo từng clip**
  (clip MC sản phẩm/phim 3M → `auto365`; kênh GLV → `glv`; teaser/highlight/clip trẻ trung, sôi động → được dùng `neon`), miễn đẹp và hợp clip.
- 8 công thức có sẵn trong `T.recipes()` — dùng làm khung, thay chữ theo lời MC:
  1 xếp tầng + vòng đôi · 2 chữ khổng lồ + sticker · 3 số đếm · 4 serif + logo 3M · 5 "Luật #1" hộp nghiêng ·
  6 lao ngang (2 dòng ngược chiều) · 7 kiểu tạp chí (giãn chữ + serif) · 8 đinh + chữ viết tay chốt.
- **Khi nào dùng**: hook mở đầu (0–3 s), tiêu đề chương, câu "đinh"/hiểu lầm ("tối ≠ mát"), số liệu đã xác nhận, CTA,
  teaser/highlight (thay cho chữ đỏ đơn). Không thay chữ pop up theo từng từ quanh MC (`e365.Word`) và phụ đề.
  Mỗi clip ~2–5 khối, không khối nào trùng công thức với khối liền trước.

## 3. Luật Auto365 thắng mẫu (giữ nguyên luật cũ)
- **Chữ không dính sát** (21/11/2026): dòng xếp tầng hở ≥ 0,25 × cỡ chữ dòng dưới (mẫu xếp sát hơn). `Card.check` bắt lỗi.
  Sticker/vòng **đè có chủ đích** chỉ được đè GÓC (~1/3 sticker nằm trên chữ), không che lõi chữ chính.
- **Không glow, không flare, không viền phát sáng tách màu, không chuyển cảnh mặt nạ hình sao/hoa** (style.md "Không làm").
  Bóng mềm thôi (thẻ chữ nằm trên cảnh → chỉ soft shadow).
- **Chữ "3M" → logo 3M** (ô trắng, `D:\Logo 3M.png`), `text_img` tự thay (04/12/2026).
- **Không bịa số**: `num()` chỉ dùng số từ lời MC đã xác nhận / in trên hộp / thông số chính thức, kèm chip nguồn.
- Chữ pop up phải **đủ ý theo lời MC** (04/12/2026), không keyword cụt; rà chính tả + tên sản phẩm.
- Chữ đứng yên ≥ 1,2 s (Card tự kéo `t_out`); trong vùng an toàn (khối tự thu/dời vào trong 7 % mép); không đè mặt, sản phẩm, logo Auto365.
- Highlight PPF: vẫn không grain (halftone là vân in trên chữ, không phải nhiễu hình — muốn tắt: `halftone=False`).

## 4. Soát trước khi gửi
`python typo_hook.py --demo` không lỗi; với khối thật: `c.check(W, H)` rỗng → xuất preview trên khung thật →
xem ảnh khung cuối của từng khối (dấu tiếng Việt, sticker không che chữ, tràn mép) + dải 12 fps lúc vào (nhoè vừa phải).
