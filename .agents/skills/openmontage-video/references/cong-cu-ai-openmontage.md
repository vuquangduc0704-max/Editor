# Công cụ AI tạo/xử lý media trong OpenMontage — chọn gì cho xưởng clip ô tô

Tài liệu học từ OpenMontage (chỉ đọc, không chạy), áp cho máy Windows 11 + RTX 4060 8 GB, ưu tiên chạy miễn phí trên máy.
Mọi đường dẫn nguồn tính từ thư mục `OpenMontage/` của repo Editor. Số VRAM lấy từ `resource_profile` / bảng biến thể trong code tool.

## 0. Luật chung (đọc trước khi dùng bất kỳ công cụ AI nào)

1. **Ảnh/video AI chỉ để minh hoạ**, không bao giờ làm bằng chứng: không dùng AI để "chứng minh" thông số, độ cách nhiệt, độ bóng PPF, trước/sau thi công. Bằng chứng = footage thật, ảnh thông số chính thức, đo đạc thật.
2. **Không chữ, không logo, không biển số trong prompt.** Model vẽ chữ sai (nguồn: `skills/creative/image-gen-usage.md` mục Common Pitfalls; `skills/creative/video-gen-prompting.md` mục What to Avoid). Tên xe, mã phim, logo hãng/logo 3M, CTA → chèn bằng lớp chữ/ảnh logo thật ở bước dựng. Biển số trong ảnh AI phải trống hoặc che; tuyệt đối không bịa biển số, không bịa logo hãng.
3. **Không giả xe thật cụ thể bằng AI** khi clip nói về xe đó: AI không vẽ đúng chi tiết đời xe (đèn, lưới tản nhiệt, mâm). Cần xe đúng → dùng footage/ảnh thật. AI chỉ cho cảnh khái niệm (nắng gắt, tia UV, nhiệt, đường phố chung chung, xe không rõ hãng).
4. **Cục bộ trước, trả phí sau.** Công cụ `runtime = API` hoặc cần `env:*_API_KEY` là gọi mạng/tốn tiền → phải báo anh, nêu chi phí và được đồng ý trước khi chạy (nguồn: `skills/meta/capability-extension.md` — "Requires user approval before first paid API call", "Calling external APIs without user knowledge" bị cấm).
5. **Xử lý là bước chuẩn bị tư liệu (asset-prep), làm TRƯỚC khi dựng**: tách nền, phóng nét, phục hồi mặt đều xong trước bước compose (nguồn: `skills/creative/upscale-usage.md`, `skills/creative/bg-remove-usage.md`).
6. **Không sửa tool gốc trong `OpenMontage/tools/`**; thiếu thì viết script riêng trong thư mục dự án, idempotent, ghi lý do (nguồn: `skills/meta/capability-extension.md`).

## 1. Bảng việc → công cụ

Ký hiệu: **Máy** = chạy cục bộ miễn phí; **Key** = cần API key, có thể tốn phí; **4060** = có hợp RTX 4060 8 GB không.

| Việc cần | Công cụ OpenMontage (file) | Máy / Key | GPU / VRAM | 4060 8 GB | Lưu ý chất lượng / luật |
|---|---|---|---|---|---|
| Tách nền xe, sản phẩm (ảnh, khung hình) | `bg_remove` (`tools/enhancement/bg_remove.py`, rembg) | Máy (HYBRID: CPU hoặc GPU qua onnxruntime-gpu) | vram 0, ~1–3 s/ảnh CPU, <0,5 s GPU | Hợp | Xe/sản phẩm cạnh sắc → model `u2net`, **tắt** alpha matting; người → `u2net_human_seg`; tóc/lá → `isnet-general-use` + alpha matting. Soát viền halo ở độ phân giải gốc. Kính xe trong suốt hay bị khoét/lem → kiểm tra kỹ vùng kính. Nguồn: `skills/creative/bg-remove-usage.md` |
| Tách nền video phông xanh | `green_screen_processor`, `green_screen_composite` (`tools/video/`) | Máy (ffmpeg chromakey hoặc rembg) | vram 0 | Hợp | Chế độ `auto` tự chọn chromakey/rembg. Nguồn: code tool |
| Phóng nét ảnh / video thấp (480p, 720p) | `upscale` (`tools/enhancement/upscale.py`, Real-ESRGAN) | Máy | ~2 GB VRAM, RAM 4 GB | Hợp | Ảnh thật → `RealESRGAN_x4plus`; đồ hoạ phẳng → `..._anime_6B`. 720p→1080p dùng **2x**, 480p→1080p dùng 4x; không vượt 4x một lần; nguồn đã 1080p thì **không** phóng. Denoise 0,5 (sạch) → 0,7–0,8 (nhiễu), không quá 0,8. Video chậm 5–10 lần thời gian thực → chỉ phóng cảnh chính. Soát chi tiết bịa (vân kim loại, chữ trên tem). Nguồn: `skills/creative/upscale-usage.md` |
| Phóng nét qua dịch vụ | `minicut_upscale` | Key (API, cần mạng) | — | — | Chỉ khi anh đồng ý |
| Phục hồi mặt MC mờ/nén nặng | `face_restore` (`tools/enhancement/face_restore.py`, CodeFormer/GFPGAN) | Máy | ~2 GB | Hợp | Chỉ dùng khi mặt **hỏng**; mặt ổn thì dùng `face_enhance` (ffmpeg, làm mịn/cân màu). Fidelity 0,5 → 0,7 cho webcam. Thứ tự: restore rồi mới enhance. Soát nhân dạng còn đúng người, không nhấp nháy giữa các khung. Nguồn: `skills/creative/face-restore-usage.md` |
| Làm đẹp mặt/da, mắt, chỉnh màu | `face_enhance`, `eye_enhance`, `color_grade` (`tools/enhancement/`) | Máy (ffmpeg) | vram 0 | Hợp | `color_grade` dùng để đồng màu giữa ảnh stock, ảnh AI và footage (nguồn: `skills/creative/image-provider-usage.md` "Color Grade Everything") |
| Tạo ảnh minh hoạ AI trên máy | `local_diffusion` (`tools/graphics/local_diffusion.py`, diffusers) | Máy | 4 GB tối thiểu; mặc định SD 2.1 base 512×512; SDXL chạy được nhờ CPU offload "giữ SDXL trong 8 GB" | Hợp (chậm ~30 s+/ảnh) | Chất lượng thấp hơn API; ảnh 512 px → phóng nét bằng `upscale` trước khi dùng 1080p. Nguồn: `skills/creative/image-provider-usage.md`, code tool |
| Tạo ảnh AI qua ComfyUI trên máy | `comfyui_image` (`tools/graphics/comfyui_image.py`) | Máy (cần server ComfyUI, `COMFYUI_SERVER_URL`) | khai báo 8 GB | Hợp **có điều kiện** | Workflow kèm theo (`tools/_comfyui/workflows/flux2-txt2img.json`) dùng `flux2-dev-nvfp4` — NVFP4 nhắm GPU Blackwell (RTX 50); trên 4060 (Ada) nên thay bằng workflow FLUX/SDXL bản fp8 hoặc GGUF (tool cho phép `custom_workflow`) |
| Tạo ảnh AI qua API | `flux_image`, `openai_image`, `grok_image`, `recraft_image`, `google_imagen`, `seedream_image`… (`tools/graphics/`) | Key, ~0,02–0,25 USD/ảnh | — | — | Chỉ khi anh đồng ý. `grok_image`/`openai_image` mạnh sửa ảnh có sẵn; `recraft_image` vẽ logo/vector nhưng vẫn **không tin chữ** → không dùng làm logo hãng. Nguồn: `skills/creative/image-provider-usage.md` |
| Ảnh/video stock miễn phí | `pexels_image`, `pixabay_image`, `pexels_video`, `pixabay_video` | Key miễn phí (`PEXELS_API_KEY`, `PIXABAY_API_KEY`), cần mạng | — | — | Ảnh thật > ảnh AI cho cảnh đời thực. Không trộn stock và AI trong **cùng một cảnh**. Nguồn: `skills/creative/image-provider-usage.md` |
| Tạo video AI ngắn trên máy — nhẹ | `wan_video` biến thể `wan2.1-1.3b` (`tools/video/wan_video.py`, `_shared.py`) | Máy | 8 GB, RAM 16 GB, 16 fps | Hợp (vừa khít) | Chất lượng "medium"; mỗi lần ~5 s (độ dài huấn luyện của Wan); dài hơn thì nối image-to-video. Hợp cảnh khái niệm, không hợp cận cảnh xe đúng đời |
| Video AI trên máy — khá | `wan_video` biến thể `wan2.2-ti2v-5b` | Máy | khai 12 GB; code tự chọn int8/int4 + offload tuần tự khi VRAM thiếu (`tools/video/_wan_engine.py`) | Chạy được nhưng **chậm**, giảm độ phân giải | Có text→video và image→video (dựng từ ảnh thật của xe → chuyển động nhẹ). 24 fps |
| Video AI trên máy — nặng | `ltx_video_local` (12 GB), `hunyuan_video` (14 GB), `cogvideo_video` 5B (12 GB), Wan 2.2 A14B (40 GB), Wan 2.1 14B (24 GB) | Máy | 12–40 GB | **Không hợp** (trừ khi bản lượng tử hoá) | `cogvideo-2b` 6 GB vừa máy nhưng 8 fps, chất lượng trung bình |
| Video AI qua ComfyUI | `comfyui_video` | Máy (server ComfyUI) | Workflow Wan 2.2 14B FP8 kèm theo cần 16 GB; workflow tự làm 8–12 GB (Wan 2.1 1.3B, LTXV FP8, Wan 2.2 GGUF) | Chỉ workflow nhẹ | Tool tự nói "không hứa mọi workflow vừa 8 GB" |
| Video AI qua API (chất lượng cao) | `seedance_video`, `kling_video`, `veo_video`, `sora_video`, `runway_video`, `ltx_api_video`, `grok_video`, `minimax_video`, `pika_video`… | Key, trả phí | — | — | Seedance 2.0 là mặc định cao cấp của OpenMontage (có âm thanh đồng bộ, nhiều shot). `grok_video` hợp mang sản phẩm từ ảnh tham chiếu vào chuyển động. Chỉ khi anh đồng ý. Nguồn: `skills/creative/video-gen-prompting.md`, `prompting/seedance-prompting.md`, `prompting/grok-prompting.md` |
| Nhạc nền — thư viện có sẵn trên máy | `music_library` (`tools/audio/music_library.py`) | Máy (quét thư mục) | 0 | Hợp | Ưu tiên số 1: nhạc đã duyệt/đã có bản quyền |
| Nhạc nền — tải miễn phí | `pixabay_music` (không cần key, giấy phép Pixabay, không cần ghi nguồn); `freesound_music` (cần key, CC — **soát từng giấy phép**) | Mạng, miễn phí | 0 | — | Nguồn: code tool |
| Nhạc nền — AI trên máy | `comfyui_music` (ACE-Step v1 3.5B qua ComfyUI) | Máy | khai 8 GB, RAM 8 GB | Hợp **vừa khít** | Cần `ace_step_v1_3.5b.safetensors`; luôn để nhạc không lời cho nền |
| Nhạc nền — AI trả phí | `music_gen` (ElevenLabs, ~0,05 USD/30 s), `suno_music`, `elevenlabs_soundtrack`, `google_music`, `fal_elevenlabs_music` | Key | — | — | Prompt: `[thể loại], [BPM], [giọng/mood], [nhạc cụ], [năng lượng], [mục đích]`; `force_instrumental=true`; nhạc thấp hơn lời 18–20 dB. Nguồn: `skills/creative/music-gen-usage.md` |
| Khử ồn / làm rõ giọng | `audio_enhance` (`tools/audio/audio_enhance.py`, ffmpeg) | Máy | 0 | Hợp | Preset `noise_reduce` (afftdn), `voice_clarity` (EQ 200 Hz −3, 3 kHz +3, 5 kHz +2 + nén), `podcast`, `broadcast`. Xưởng đã có skill `am-thanh-mc` (DeepFilterNet) mạnh hơn → dùng skill đó làm chính, preset này là dự phòng |
| Lip-sync video có sẵn với tiếng mới | `lip_sync` (`tools/avatar/lip_sync.py`, Wav2Lip, cần `WAV2LIP_PATH`) | Máy | 4 GB, RAM 4 GB | Hợp | Mặt chính diện ≤ 30°, ≥ 100 px; tiếng sạch; độ dài lệch ≤ 10 %. Nháp `wav2lip` + `resize_factor=2`, bản cuối `wav2lip_gan` + `resize_factor=1`; padding mặc định `[0,10,0,0]`. Nguồn: `skills/creative/lip-sync-usage.md` |
| Lip-sync qua API | `kling_lip_sync`, `heygen_*` | Key | — | — | Chỉ khi anh đồng ý |
| Ảnh tĩnh → người nói (avatar) | `talking_head` (`tools/avatar/talking_head.py`, SadTalker, cần `SADTALKER_PATH`) | Máy | 4 GB | Hợp | Ảnh chính diện ≥ 512 px, sáng đều; tạo tiếng trước rồi mới tạo mặt; `expression_scale` 0,7 cho kiểu chuyên nghiệp. **Không** dùng giả MC thật hay khách hàng thật khi chưa có đồng ý. Nguồn: `skills/creative/talking-head-gen-usage.md` |
| Giọng đọc AI trên máy | `piper_tts` (`tools/audio/piper_tts.py`) | Máy (CPU) | 0 | Hợp | Các TTS còn lại (ElevenLabs, Google, Azure, OpenAI…) đều cần key |
| Thế giới / cảnh 3D liền mạch | `threejs_world`, `blender_world` (6 GB), `atlas_3d`, `fal_3d` (Key) | Máy (Three.js, Blender) / Key | Blender 6 GB | Hợp (Blender) | Không dùng đường này cho xoay sản phẩm đơn lẻ hay bay cảnh AI không có scene graph. Nguồn: `skills/creative/3d-world-generation.md` |
| Phiên âm, tách cảnh, tự reframe 9:16 | `transcriber` (faster-whisper), `scene_detect`, `auto_reframe` (ffmpeg) | Máy | 0–nhỏ | Hợp | Dùng cho kiểm kê tư liệu |

Cách chọn nhanh qua bộ định tuyến: `image_selector` / `video_selector` với `allowed_providers` giới hạn về nguồn miễn phí, ví dụ `["pexels", "pixabay", "local_diffusion"]` (nguồn: `skills/creative/image-provider-usage.md`).

## 2. Luật viết prompt ảnh (áp cho ô tô)

Nguồn: `skills/creative/image-gen-usage.md`, `skills/creative/image-provider-usage.md`.

- **Cấu trúc 3 phần, 2–3 câu**: (1) hướng máy/ánh sáng riêng của cảnh — cỡ cảnh, nguồn sáng, độ sâu trường ảnh, chất liệu; (2) neo phong cách chung của clip, rút gọn 5–10 chữ (không dán nguyên câu style vào mọi prompt, kẻo cảnh nào cũng giống nhau); (3) mô tả chủ thể cụ thể.
- **Cụ thể thay vì chung chung**: không viết "a car in the sun"; viết "dark grey SUV parked on an open concrete lot at noon, harsh overhead sun, heat shimmer above the bonnet, deep hard shadows under the body".
- **Ảnh tả thực**: thêm máy/ống kính, ví dụ "shot on full-frame camera, 85mm f/1.4, shallow depth of field".
- **Đồng bộ cả bộ ảnh**: làm 1 ảnh "hero" chất lượng cao nhất, dùng làm ảnh tham chiếu (image-to-image) cho các ảnh sau; khoá seed chỉ là phụ trợ.
- **Kích thước**: FLUX là bội số của 16 — 16:9 `1920x1088`, 9:16 `1088x1920`; local SD thì tạo 512/768 rồi phóng nét.
- **Tránh**: chữ/logo/biển số (thêm ở bước dựng); bàn tay cận cảnh (hay lỗi ngón); prompt quá dài; xe đúng đời cụ thể.
- **Negative prompt gợi ý cho xe** (local_diffusion hỗ trợ `negative_prompt`): `text, watermark, logo, license plate characters, brand emblem, deformed wheels, extra wheels, warped body panels, melted reflections, blurry`.

## 3. Luật viết prompt video AI (áp cho ô tô)

Nguồn: `skills/creative/video-gen-prompting.md`, `skills/creative/prompting/ltx-prompting.md`, `hunyuan-prompting.md`, `seedance-prompting.md`, `veo-prompting.md`, `grok-prompting.md`.

**Khung 5 ô bắt buộc** (điền đủ là thay đổi hiệu quả nhất):
`[Chủ thể]` loại xe chung + màu + đặc điểm phân biệt → `[Chuyển động chủ thể]` theo thứ tự thời gian → `[Bối cảnh]` nơi chốn, giờ trong ngày, thời tiết → `[Không gian]` cỡ cảnh, vị trí trong khung, tiền/trung/hậu cảnh và chúng thay đổi thế nào → `[Máy quay]` tốc độ phát → độ cao → góc → tiêu cự/DoF → độ ổn định → chuyển động.

**Chuyển động máy — không được lẫn nhóm**:
- Tịnh tiến (máy di chuyển): dolly in/out, truck trái/phải, pedestal lên/xuống.
- Xoay tại chỗ: pan, tilt, roll.
- Chỉ ống kính: zoom, rack focus, pull focus. **dolly ≠ zoom, pan ≠ truck.**
- Đặc trưng xe hay dùng: orbit/arc quanh xe, tracking song song xe chạy, crane lên lộ toàn cảnh, low-angle tracking sát đất ở mâm.
- **"static camera" là tuyệt đối**: không di chuyển, không zoom, không đổi nét. Có bất kỳ chuyển động nào thì đừng viết static.
- Viết **kết quả** của chuyển động: "camera trucks right to reveal the full side profile of the sedan", không chỉ "camera trucks right".
- Nhiều chuyển động thì tách theo thứ tự: "first … then …" (Hunyuan làm theo thứ tự xuất hiện; gộp một mệnh đề sẽ bị rơi một cái).
- Đổi nét: nêu cả điểm đầu và điểm cuối ("focus on the side mirror at start, pulls to the rear wheel by end").

**Độ dài prompt theo model**: LTX-2 ≤ 80 chữ; Runway ≤ 60; Hunyuan 80–200; Sora/Veo 100–250; Seedance 200–400 (cảnh chính) / 80–150 (cảnh chèn); Wan 2.2 200–400. Prompt ngắn = model tự do; prompt dài = kiểm soát nhiều.

**Image-to-video (cách an toàn nhất cho xe)**: đưa ảnh/khung hình THẬT của xe vào, prompt CHỈ tả chuyển động (chủ thể, môi trường, máy quay), không tả lại ngoại hình — ảnh đã quyết định ngoại hình. Ví dụ: "Sunlight sweeps slowly across the bonnet, reflections glide along the door panel. Camera performs a slow arc to the right at hip height."

**Nhiều shot / nhiều lần tạo**: lặp lại nguyên văn 3–6 đặc điểm nhận dạng xe ở mỗi shot ("matte black SUV, chrome window trim, 20-inch five-spoke wheels"); đại từ hay "the same car" không có tác dụng.

**Tránh**:
- Tính từ cảm xúc ("epic", "sang trọng", "cinematic") → thay bằng nguyên nhân hình ảnh: "low angle, 24mm, sun directly behind the car, lens flare on the roof rim".
- Chữ, logo, biển số đọc được (model không vẽ đúng) → để trống, chèn ở bước dựng.
- Vật lý phức tạp (nổ, nước bắn mạnh, va chạm) dễ lỗi; xe chạy đều, ánh sáng lướt, khói nhẹ thì ổn.
- Ánh sáng mâu thuẫn ("bright noon" + "dark moody") — chọn một kiểu và giữ.
- Lớp phủ (tiêu đề, HUD) không phải tiền cảnh — nếu nói thì nói riêng, tốt nhất không đưa vào prompt.
- Mỗi model ~30 % kết quả có lỗi (LTX) → tạo vài seed rồi chọn; gặp lỗi thì rút gọn: đứng máy, đơn giản hành động, thử lại. Lưu seed tốt.

**Thông số kỹ thuật**: LTX số khung phải thoả `(n-1) % 8 == 0` (25, 49, 73, 97, 121…), ~5–8 s mỗi lần; Wan ~5 s mỗi lần, 16 fps (1.3B) hoặc 24 fps (5B) — khi dựng 25/30/50 fps phải nội suy hoặc dùng làm cảnh chèn ngắn.

**Mẫu prompt (image-to-video từ ảnh thật, model nhẹ trên máy)**:
```
The parked dark grey SUV stays still while late-afternoon sunlight slides
across the windshield and side windows, reflections moving slowly along
the doors. Light dust drifts in the warm air. Camera dollies in slowly at
hip height toward the front quarter, focus held on the headlight.
Warm golden-hour side light, soft long shadows.
```

## 4. Quy trình gợi ý trong xưởng

1. Thiếu tư liệu → tìm footage/ảnh thật trước (NAS, nguồn hãng, stock miễn phí); chỉ khi không có mới tạo AI, và chỉ cho cảnh khái niệm.
2. Ảnh AI: `local_diffusion` (hoặc ComfyUI workflow nhẹ) → `upscale` 2x/4x → `color_grade` đồng màu với footage → dựng, chữ/logo thêm bằng lớp riêng.
3. Video AI ngắn: ưu tiên image-to-video từ khung hình thật bằng `wan_video` (1.3B hoặc 5B lượng tử hoá); mỗi đoạn ≤ 5 s, dùng làm cảnh chèn.
4. Tư liệu kém: `upscale` (và `face_restore` nếu mặt MC hỏng) trước khi dựng.
5. Muốn dùng bất kỳ công cụ Key nào → báo anh tên dịch vụ + chi phí ước tính, chờ đồng ý.
6. Soát cuối: không có chữ/logo/biển số bịa trong hình AI, không có ảnh AI đứng ở vị trí "bằng chứng".

## 5. Mở rộng năng lực (khi chưa có công cụ)

Nguồn: `skills/meta/capability-extension.md`, `skills/meta/skill-creator.md`.

- Phân loại khoảng trống: biến đổi một lần → script trong thư mục dự án; nhu cầu lặp lại → playbook/component; thiếu nhà cung cấp → wrapper `BaseTool` riêng; thiếu kiến thức → tìm hiểu rồi ghi thành skill.
- Script phải idempotent (chạy lại an toàn), chỉ tạo file đầu ra, không gọi API ngoài khi chưa được đồng ý, báo anh "đã viết script X vì công cụ có sẵn không làm được Y".
- Skill mới chỉ viết khi lặp lại được; phải có: khi nào dùng, điều kiện cần, các bước có ví dụ, bảng tự chấm điểm, lỗi hay gặp; cụ thể, có chủ kiến ("làm A vì…, rơi về B khi…"), không viết dài hơn mức cần.
