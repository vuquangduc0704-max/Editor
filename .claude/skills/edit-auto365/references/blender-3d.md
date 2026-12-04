# Dựng 3D chân thực bằng Blender (headless) — `scripts/blender3d.py` + `scripts/blender/`

Dùng khi clip cần minh hoạ 3D **thật** (vật liệu, ánh sáng studio) mà ảnh AI/2D không làm được: cấu trúc nhiều lớp
của phim cách nhiệt, sản phẩm có file mô hình (đèn, phụ kiện). Render ra PNG/MP4/MOV, chữ tiếng Việt vẽ SAU bằng e365.

## Cài / kiểm
```
<python> scripts/blender3d.py --install   # Blender 4.5 LTS portable .zip chính thức → $WS/tools/blender/ (kiểm SHA-256, chạy lại không tải lại)
<python> scripts/blender3d.py --check     # in phiên bản + GPU Cycles; mã 0 = sẵn sàng
```
- Tìm Blender theo thứ tự: biến `E365_BLENDER` → `$WS/tools/blender/*/blender.exe` → PATH. `$WS` = thư mục cha của `scripts/`
  (chạy thẳng từ thư mục skill trên Windows → tự dùng `D:\Clip Ai`). Không cài gì vào ổ C.
- Máy anh (28/11/2026): Blender **4.5.17 LTS** ở `D:\Clip Ai\tools\blender\blender-4.5.17-windows-x64\`, GPU **OptiX + CUDA** (RTX 4060).

## Gọi
```
<python> scripts/blender3d.py render film_layers <out_dir> --frames 1 72 --fps 24 --res 1920 1080 \
         [--args '{...}' | --args-file a.json] [--samples 32] [--alpha] [--only 1 36 72] [--video out.mp4|out.mov]
```
```python
import blender3d as B3
pngs = B3.render("film_layers", out_dir, args={...}, frames=(1, 72), res=(1920, 1080), fps=24,
                 engine="CYCLES", samples=32, alpha=False, only=None, view="AgX", exposure=0.0)
B3.to_video(pngs, "x.mp4", 24)    # .mp4 = h264 crf 12 yuv420p · .mov = ProRes 4444 có alpha (thả thẳng vào CapCut)
```
- Chạy `blender -b --factory-startup -P scripts/blender/<cảnh>.py -- @out_dir/_args.json`. Ra `out_dir/f_0001.png…`,
  `timing.json` (giây/khung), file phụ của cảnh.
- `--only` = chỉ render vài khung lẻ, cùng nhịp hoạt cảnh → **soát nhanh trước khi render cả đoạn** (luôn làm).
- Cycles: GPU OptiX → CUDA → CPU; 32 sample + adaptive 0.03 + khử nhiễu **OIDN chạy GPU** (prefilter Accurate — sạch hơn
  OptiX denoiser với màng trong/kim loại; OptiX để hạt li ti), persistent data, caustics tắt.
- Màu: `view="AgX"` + look **Medium High Contrast** (mặc định). `view="Khronos PBR Neutral"` giữ màu vật liệu sát hơn nhưng
  nền trắng dễ ngả kem/cháy — chỉ dùng khi cần màu thương hiệu chính xác và đã hạ đèn nền.
- EEVEE (`--engine EEVEE`) chạy được nhưng trên máy anh **chậm hơn** (17,5 s/khung) và màng trong bị hạt → **dùng Cycles**.

## Thời gian đo thật (RTX 4060, 1920×1080, 32 sample, OIDN GPU)
| Cảnh | s/khung | 72 khung (gồm khởi động) |
|---|---|---|
| film_layers 5 lớp | 2,53 (2,3–3,2) | 183 s |
| turntable (mô hình đơn giản) | 1,83 | 133 s |
| EEVEE film_layers (1 khung) | 17,5 | — |

## Cảnh `film_layers` — cấu trúc nhiều lớp phim cách nhiệt (exploded view)
Tấm mỏng bo góc xếp chồng → tách dần (ease, lệch nhịp nhẹ lớp ngoài trước) → (tuỳ chọn) ghép lại. Máy đứng yên + tiến chậm 5 %.
args (đều tuỳ chọn):
- `layers`: `[{"name": "Lớp phủ chống trầy", "kind": "hardcoat"}, …]` — thứ tự **trên → dưới** (ngoài → trong).
  `kind`: `hardcoat` (trong, xanh nhạt) · `pet` (trong) · `ceramic` (nano-ceramic xám khói) · `metal` (kim loại phún xạ bạc, bán trong)
  · `adhesive` (keo, ngà) · `liner` (màng lót xanh xám) · `red` (đỏ 3M, dùng tiết chế) · `dark`. Đè được `color` "#RRGGBB",
  `opacity` 0–1, `rough`, `thickness` (m, mặc định 0.018). Mặc định 5 lớp: chống trầy / PET / nano-ceramic / keo / màng lót.
- `size` [1.6, 1.0] m · `radius` 0.05 · `gap` 0.22 (khoảng tách) · `shift` 0 (lệch ngang mỗi lớp) · `yaw` −28° · `tilt` 0
- `layout`: `stack` (tấm nằm, tách theo chiều đứng — mặc định) | `stand` (tấm đứng, lớp ngoài cùng hướng về máy, tách theo
  chiều sâu — giống ảnh cấu trúc phim của hãng; nên kèm `"shift": 0.08` để thấy mép từng lớp)
- `open` [0.10, 0.55] (tỉ lệ thời lượng) · `close` null | [0.78, 0.98] (ghép lại) · `stagger` 0.05
- `cam`: `{"elev": 24, "dist": 7.0, "lens": 70, "fstop": 8, "dolly": 0.05, "shift_x": 0.08, "shift_y": 0}` — `shift_x` > 0 đẩy khối
  sang trái, **chừa bên phải cho nhãn**; `dolly` 0 = máy đứng yên.
- `bg` "#EEEAE4" · `world` 0.55 · `key/fill/rim/top` hệ số đèn · `flags` true.

**`layers.json`** (trong out_dir): `res, fps, frame_start, frame_end, layers[i] = {index, name, kind, frames:[{f, center, corners[4],
right, left, front, back, anchor_right, anchor_left}]}` — toạ độ **pixel, gốc trên-trái** (như Pillow), phần tử thứ 3 = độ sâu (m).
Ghép chữ e365: mỗi khung đọc `layers[i].frames[f - frame_start]`, nhãn đặt ở cột phải cố định (vd. x = 1500), đường dẫn mảnh
từ `anchor_right` ra cột nhãn (đường thẳng/gấp khúc 1 lần, màu `INK_DARK` hoặc `RED`), chấm tròn nhỏ ở điểm neo; chỉ hiện nhãn
khi lớp đã tách (khoảng cách `center.y` giữa 2 lớp kề ≥ ~60 px); chữ Be Vietnam Pro/Inter theo `style.md`, soát `check_layout`.
Đã thử: chồng điểm neo lên khung 36 và 72 → khớp đúng góc từng lớp.

## Cảnh `turntable` — sản phẩm trên bệ
Nạp `.glb/.gltf/.obj/.fbx/.stl` (bỏ camera/đèn đi kèm), co về `size`, đặt lên bệ tròn trắng, xoay chậm (tổng bị kẹp ≤ 40°)
và/hoặc máy tiến chậm. Máy **nằm ngang + shift** (đường dọc thẳng). Ra `anchors.json` (center/top/base theo khung).
args: `model` (bắt buộc) · `size` 1.0 · `yaw0` 180 (mô hình chuẩn Blender/glTF mặt trước hướng −Y; máy ở phía +Y) ·
`rot` [−15, 15] · `dolly` 0 · `cam` `{"elev": 12, "azim": -25, "lens": 85, "fstop": 8, "fill": 0.45, "level": true}` ·
`pedestal` `{"color", "rough", "h", "r"}` | false · `power` 0.15 · `bg_light` 1.0 · `reflect` 1.0 · `flags` true.
Đã thử với khối đèn tự tạo bằng bpy xuất .glb (thân đen bóng, vành crôm, thấu kính, nút đỏ).

## Gu Auto365 (bắt buộc)
- ĐƯỢC: studio sáng, nền vô cực trắng ấm/xám nhạt, chất liệu thật (kính, PET, gốm, kim loại, keo), máy **đứng yên hoặc
  tiến/lùi chậm** có ease, xoay vật ≤ 40°, DOF nhẹ, tone đỏ–trắng–đen (đỏ chỉ làm điểm nhấn).
- CẤM: mũi tên, máy xoay quanh/tracking/lắc, lưới tổ ong, vòng sóng, chùm tia có lõi, glow kiểu game, flare, khói, speed line,
  **chữ trong render** (chữ vẽ sau bằng e365), màu neon/tím UV.

## Mẹo ánh sáng / vật liệu (product viz — Blender/3ds Max/KeyShot/SketchUp)
- **Nền vô cực** (sàn cong lên tường, không đường chân trời); **cắt sàn ngay sau máy quay** — mặt sáng phía sau máy sẽ phủ
  trắng mọi vật bóng (`front=` trong `cyclorama`).
- **Đèn 3 điểm area lớn**: key = softbox lớn trước-trái-cao (mềm), fill phải yếu (~⅓), rim dải hẹp sau-cao (tách viền), tấm trần.
  **Tấm đen ngoài khung** (negative fill / flag) để kính, màng trong, kim loại có viền tối → rõ khối.
- **Phơi sáng cho VẬT, đèn riêng cho NỀN**: vật đặc màu đậm (đỏ 3M, đen bóng) cần đèn vật thấp (`power` 0.15) + `bg_light` cho nền
  trắng; để đèn vật mạnh → kênh R cháy, AgX đẩy đỏ thành hồng, đen thành xám (đã gặp khi thử). Màng trong thì đèn mạnh hơn được.
- World: sáng đều cho ánh khuếch tán nhưng **tối với tia phản xạ** (Light Path "Is Glossy Ray") như studio tối sau máy.
- **PBR**: nhám (roughness) là thứ quyết định "thật": nhựa bóng 0.2–0.35, kim loại xước 0.15–0.25, gốm 0.2, màng PET 0.02;
  **bevel mọi cạnh** (cạnh sắc 100 % trông giả) — cạnh bevel bắt vệt sáng.
- **Màng mỏng/kính mỏng**: dùng Transparent (màu nhuộm) ↔ Principled theo độ đục + phản xạ Fresnel chỉ ở mặt trước
  (`mat_film`): sạch nhiễu, nhẹ hơn kính khúc xạ thật; mặt cạnh dùng vật liệu đặc/đậm hơn (như mép kính) → tấm trong vẫn rõ trên
  nền trắng. Không tính Fresnel ở mặt sau (bị phản xạ toàn phần → thành gương).
- **Camera vật lý** 50–85 mm (sản phẩm 70–85 mm, ít méo), f/5.6–8 DOF nhẹ, lấy nét vào vật; **phối cảnh 2 điểm**: thân máy
  nằm ngang + `shift_y` thay vì chúc máy → đường dọc thẳng.
- Màu: AgX/Filmic (không dùng Standard — cháy trắng); khử nhiễu (OIDN) + ít sample thay vì nhiều sample.

## Nền trong suốt (ghép CapCut)
`--alpha` → nền thành shadow catcher (nền alpha 0, giữ bóng đổ bán trong suốt), PNG RGBA; `--video x.mov` → ProRes 4444
(yuva444p12le). Đã thử 1 khung 960×540. Màng trong trên nền trong suốt hơi lấm tấm hạt hơn bản nền trắng — tăng `--samples 64` nếu ghép nền tối.

## Hạn chế
- Mac: `--install` chỉ in hướng dẫn tải .dmg (chưa tự cài). Linux: tar.xz (chưa thử).
- Đã thử `layout: "stand"` + `shift` và `close` (khung lẻ). Chưa thử file .obj/.fbx/.stl thật của người dùng (chỉ .glb tự tạo);
  mô hình lớn (nhiều triệu tam giác) sẽ chậm hơn số đo trên.
- turntable: nóc vật màu sáng có thể hoà vào nền trắng (tấm trần mạnh) → giảm `top` hoặc đổi `bg`.
