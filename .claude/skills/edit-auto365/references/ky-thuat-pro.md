# Kỹ thuật dựng chuyên nghiệp — học từ AE, Premiere, DaVinci Resolve, Blender, 3ds Max, SketchUp (28/11/2026)

Anh giao: học kỹ năng edit/thiết kế 2D–3D của các phần mềm chuyên nghiệp để nâng skill. Xưởng không chạy các phần mềm trả phí đó, nên
**học nguyên lý rồi làm lại bằng công cụ của xưởng**: `e365` (chữ, dựng), `fx_pro` (chuyển động, ghép lớp, màu), `fast3d` (RTX),
`scripts/blender3d.py` + `scripts/blender/` (3D thật, xem `references/blender-3d.md`), ffmpeg.

**Gu Auto365 luôn thắng** (`style.md`, luật 1.6.11): chân thực, tiết chế, khung thật. Kỹ thuật nào làm hình *giả hơn* thì không dùng dù phần mềm có.
Cấm: mũi tên, máy quay ảo xoay / tracking 3D lắc lư, glow kiểu game, flare không nguồn, khói, speed line, swish, chuyển cảnh hiệu ứng.

## 1. Dựng (Premiere Pro / DaVinci Resolve Edit / CapCut)
| Nguyên lý | Cách làm ở xưởng |
|---|---|
| **Cắt theo hành động** (cut on action): cắt giữa động tác (tay đưa gạt nước, cửa đang mở) → mắt bị hành động kéo, không thấy mối nối | Chọn `ss` của shot chèn sao cho động tác đang diễn ra ở khung đầu; soi 0,5 s một nhịp như luật voice off |
| **J-cut / L-cut**: tiếng cảnh sau vào trước hình (J) hoặc tiếng cảnh trước còn kéo sang hình sau (L) → chuyển cảnh mềm như phim | Voice tách theo khúc keep (`voice_pieces`) nên làm được: hình chèn vào sớm/trễ hơn tiếng 6–12 khung; dùng ở chuyển đoạn lớn (vào CTA, đổi địa điểm) |
| **Match cut**: hai cảnh cùng hình khối/chuyển động (vòng bánh xe → vòng đèn) | Chỉ khi tư liệu có sẵn; không ép |
| **Cỡ cảnh xen kẽ** toàn – trung – cận; không nối 2 shot cùng cỡ cùng góc (jump cut) | Shot chèn kế nhau đổi cỡ hoặc góc ≥ 30°; cùng khung nối tiếp → hoà tan ~6 khung (style.md) |
| **Quy tắc 180°**: hướng xe/người giữ một phía trục | Xe chạy trái→phải ở shot trước thì shot sau không đảo chiều trừ khi có shot trung gian |
| **Nhịp**: đổi hình mỗi 2–4 s, nhấn theo phách nhạc | Đặt mốc chữ/insert lệch về phách gần nhất (≤ 3 khung) khi không phá khớp lời |
| **Âm thanh**: fade 2–4 khung ở mọi mối cắt tiếng (chống "tách"), room tone lấp lỗ, ducking nhạc −12…−18 dB dưới giọng, đích −14 LUFS | Đã có trong `cut_voice`/`final_mix`; mối nối lộ tiếng tách → tăng fade |
| **Speed ramp** (Resolve Retime / CapCut curve): chậm ở khoảnh khắc đẹp (phim phủ kính, xe lăn bánh) | CapCut MCP `capcut_speed_ramp` sau duyệt; nguồn 60 fps mới chậm được mượt (DJI 4K thường 30 fps → chỉ chậm tới ~70 %) |

## 2. Màu (DaVinci Resolve Color — chuẩn ngành)
**Thứ tự node**: (1) cân bằng — phơi sáng, cân trắng theo vật trung tính (tường xám, xe trắng) → (2) primary — lift/gamma/gain, contrast quanh pivot →
(3) khớp shot → (4) secondary — chỉnh riêng vùng (đỏ thân xe, da người) → (5) look (LUT nhẹ) → (6) hoàn thiện — grain, halation, vignette.
`fx_pro.grade(exposure, contrast, saturation, temp, tint, lift, gamma, gain, lut_file)` dựng đúng thứ tự (1)(2)(5) thành chuỗi ffmpeg → đặt vào
`GRADE` của build, hoặc **từng shot** `sh(..., grade=FX.grade(...))` / `grade=FX.shot_match(khung_shot, khung_mẫu)` (build ghép sau GRADE chung).

**Đọc scopes** (`fx_pro.scopes(clip, out.png, at=giây)` → ảnh khung + waveform + vectorscope, XEM ảnh):
- Waveform: đen chạm 0–5 IRE, trắng ≤ 95–100; cả khung dồn dưới 60 = thiếu sáng (nâng `exposure`), đỉnh bẹt ở 100 = cháy (không cứu được, chọn khúc khác).
- Vectorscope: xe trắng/tường xám phải co về tâm (lệch → cân trắng `temp`/`tint`); da người nằm trên đường skin (giữa R và Yl); đỏ thân xe không vượt ô R (quá → giảm saturation riêng, không giảm cả khung).
- Đo trước/sau mỗi lần chỉnh; 2 shot cạnh nhau → waveform cùng mặt bằng.

**Shot match** `fx_pro.shot_match(src, ref, mode=…)`:
- `mode="luma"` (mặc định): khớp sáng/tương phản, an toàn khi 2 khung khác nội dung.
- `mode="rgb"`: khớp cả màu — **chỉ khi 2 khung cùng chủ thể** (2 máy quay cùng lúc, cùng xe cùng chỗ). Thử 28/11/2026: khớp cảnh cận xe đỏ theo cảnh mặt tiền → mặt người ám xanh.
- Nguồn D-Log / log (DJI D-Log M, iPhone Log) phải qua LUT chuyển Rec.709 của hãng **trước** mọi chỉnh (`grade(lut_file=…)`); nguồn thường (DJI "Normal") thì không.

**Hoàn thiện có chừng mực**: `grain` / `match_grain` (đồ hoạ sạch quá lệch cảnh quay → phủ hạt bằng đúng mức nhiễu cảnh quay),
`halation` (quầng đỏ cam nhẹ quanh đèn pha / nắng loá, amount ≤ 0,15 — không phải glow), `vignette` ≤ 0,25. Không dùng LUT "cinematic" bẻ màu xe.

## 3. Chuyển động & đồ hoạ (After Effects)
- **Easing là tất cả**: không bao giờ chuyển động tuyến tính. `fx_pro.ease(u, kind)`:
  `"out"` (vào nhanh dừng êm — chữ/thẻ/panel xuất hiện) · `"in"` (thoát khung) · `"easy"` (Easy Ease AE, zoom/đẩy máy) · `"smooth"` (Easy Ease 75 %, chuyển động "sang") · `"back"` vượt ~8 % (chỉ chip/icon nhỏ, ít).
  `fx_pro.kf(t, [(giây, giá trị, ease), …])` = keyframe AE (giữ đầu/cuối).
- **Thời lượng chuẩn** (30 fps): vào 8–14 khung, ra 6–10 khung, đứng ≥ 1,2 s (`Word.HOLD_MIN`). Vật lớn chuyển động chậm hơn vật nhỏ.
- **So le (stagger / offset)**: nhiều phần tử vào lần lượt cách 2–4 khung (`fx_pro.stagger(t, i, start, each=0.06…0.12)`) — hàng bảng, cột thông số, icon. Không cho cả cụm hiện cùng lúc.
- **Phân cấp**: 1 điểm nhìn chính mỗi lúc; keyword đỏ là nhân vật chính, chữ nối/chip là phụ (nhỏ hơn, vào sau 2–4 khung).
- **Motion blur** (AE switch / màn trập 180°): vật chuyển động nhanh (thẻ bay vào, chữ trượt dài, đẩy zoom mạnh) → `fx_pro.motion_blur(frame_fn, t, fps, samples=6)`.
  Vật đứng/chậm không cần (tốn gấp `samples` lần thời gian render).
- **Track matte / mask reveal**: chữ trồi lên qua mask (đã có trong `Word`), panel mở theo mask từ một cạnh — đẹp hơn fade.
- **Lò xo** (`spring`) chỉ cho chi tiết nhỏ; không lắc cả khung.
- **Ghép lớp cho "thật"** (AE/Nuke compositing): (1) khớp màu lớp ghép theo nền `match_color(fg, bg, alpha, 0.5)` → (2) bóng đổ mềm `soft_shadow`
  (đậm sát vật, loãng xa, cùng hướng ánh sáng cảnh) → (3) `light_wrap` (ánh sáng nền tràn mép 10–14 px) → (4) `match_grain` → (5) `comp`.
  **Phân loại trước khi ghép** (thử thật 28/11/2026 trên cảnh VF6):
  · **Vật ghép VÀO cảnh** (sản phẩm tách nền, render 3D đặt lên khung thật, ảnh hộp đặt lên bàn) → đủ 5 bước.
  · **Thẻ/khung đồ hoạ nằm TRÊN cảnh** (card ảnh minh hoạ, panel, thẻ kính, bảng) → chỉ `soft_shadow` (+ `match_grain` nếu đồ hoạ phẳng sạch);
    KHÔNG `light_wrap` (mép quầng xám, bạc thẻ) và KHÔNG `match_color` (ảnh đêm trong thẻ phải giữ tối).
  · `match_color` mặc định chỉ khớp ám màu, không khớp sáng; `luma=True` khi lớp ghép cùng điều kiện sáng với nền.
- **Kéo nét** (rack focus): `rack_focus(img, mask, blur_bg)` đổi `blur_bg` theo `kf` → chuyển chú ý MC → sản phẩm mà không cắt; dùng khi chữ/panel cần nền yên (thay cho phủ tối).

## 4. Thiết kế 2D (Photoshop / Illustrator / Figma — nguyên lý trình bày)
- **Lưới & lề an toàn**: 16:9 lề 96 px, 9:16 chừa vùng UI TikTok/Reels (đã có `safe=`); mọi khối căn theo 1 cột/lưới, không thả tự do.
- **Thứ bậc chữ**: tối đa 3 cỡ trong 1 khung (tiêu đề : thân : chú thích ≈ 1 : 0,5 : 0,33); chữ hoa có dấu cần hở dòng ≥ 0,3 × cỡ (`E.text_stack`).
- **Màu 60-30-10**: 60 % nền (ảnh thật / trắng ấm), 30 % trung tính (đen, xám), 10 % nhấn đỏ `#E31B22` — nhấn đúng chỗ cần nhìn.
- **Tương phản**: chữ trên ảnh phải đọc được ở điện thoại — đo tương phản ≥ 4,5 : 1 hoặc có viền/hộp; nền rối → hộp/kính mờ, không đổ bóng đen to.
- **Khoảng trắng**: card/panel chừa đệm ≥ 0,5 × cỡ chữ; không nhồi > 2 thông số / panel.
- **Biểu tượng**: nét đều, cùng bộ (ico_* của fx_light), không trộn icon nét với icon khối.

## 5. 3D (Blender · 3ds Max · SketchUp — nguyên lý product/archviz)
Công cụ: Blender headless (portable ở `$WS/tools/blender`), chi tiết `references/blender-3d.md`. Chỉ làm 3D khi **không có hình thật diễn tả được**
(cấu trúc lớp phim, cơ chế bên trong đèn, sản phẩm có file mô hình); khung thật vẫn là mặc định.
- **Ánh sáng sản phẩm**: softbox lớn (key) chéo 45°, fill yếu phía đối diện, rim/kicker sau lưng tách viền; nền vô cực (cyclorama) không có đường chân tường.
- **Vật liệu PBR**: kính = roughness ~0, IOR 1,5, transmission; nhựa PET = transmission + roughness 0,05–0,15; kim loại/gốm nano = metallic + roughness 0,2–0,35.
  Không vật liệu nào trắng tinh 1,0 / đen tuyệt đối 0,0 (thực tế 0,03–0,9).
- **Camera vật lý**: 50–85 mm cho sản phẩm (không méo), khẩu f/2.8–5.6 cho DOF nhẹ; máy chỉ tiến/lùi chậm, ease `easy`/`smooth`.
- **Phối cảnh 2 điểm** (archviz SketchUp/3ds Max): giữ đường dọc thẳng đứng (camera không chúc/ngửa, dùng shift) — áp cả khi chọn khung thật: khung xe/cửa hàng có đường dọc nghiêng → xoay/crop nhẹ cho thẳng.
- **Tone mapping AgX/Filmic** (không "Standard"): giữ chi tiết vùng sáng như máy quay thật; ra Rec.709.
- **Ghép 3D lên khung thật**: render nền trong suốt + shadow catcher (bóng đổ rơi đúng trên mặt phẳng thật) → ghép bằng mục 3 (khớp màu, light wrap, grain).
- **Nắng thật theo giờ/vị trí** (Sun Position — archviz): nắng TP.HCM ~10,8°N; 14h nắng chếch tây cao ~55–65° → hướng bóng, mảng nắng trên taplo phải đúng chiều với khung thật.
- **Render**: Cycles GPU (OptiX RTX 4060) ít sample + denoise OptiX/OIDN; dựng 1080p (4K chỉ khi bản giao 4K); soát khung 100 % như mọi cảnh.

## 6. Bảng nhanh: muốn hiệu ứng X → dùng gì
| Muốn | Dùng | Không dùng |
|---|---|---|
| 2 clip lệch sáng/màu | `shot_match` (luma; cùng cảnh mới rgb) + xem `scopes` | Tăng/giảm cả `GRADE` chung |
| Sản phẩm/3D ghép vào cảnh trông như dán | `match_color` → `soft_shadow` → `light_wrap` → `match_grain` | Viền trắng, bóng đen đậm |
| Thẻ ảnh minh hoạ / panel trên cảnh | `soft_shadow` (+ `match_grain`) | `light_wrap`, `match_color` (bạc thẻ, ảnh đêm sáng lên) |
| Thẻ/chữ vào khung | ease `"out"`, stagger 2–4 khung, motion blur nếu nhanh | Linear, bounce mạnh, swish |
| Nhấn sản phẩm khi MC đang nói | `rack_focus` hoặc card (khung bo góc) | Phủ đen, zoom giật |
| Đèn pha / nắng loá cho "đã" | `halation` ≤ 0,15 | Glow, lens flare |
| Cấu trúc nhiều lớp phim | Blender `film_layers` + nhãn e365 theo `layers.json` | Vẽ 2D phẳng chồng hình chữ nhật |
| Sản phẩm có file 3D | Blender `turntable` (xoay ≤ 40°) | Xoay 360° nhanh |

## 7. Soát "pro" trước khi gửi nháp (thêm vào soát hiện có)
1. Scopes 3–4 shot đại diện: không cháy, không chết đen, trắng không ám, các shot cạnh nhau cùng mặt bằng.
2. Mọi lớp ghép (ảnh, thẻ, render 3D) đã khớp màu + hạt; không viền cứng.
3. Mọi chuyển động có ease; không có gì xuất hiện/biến mất "bụp" trừ chủ đích.
4. Không quá 1 điểm nhấn đỏ trong khung cùng lúc.
5. Mối cắt tiếng có fade, không tách.
