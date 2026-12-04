---
name: edit-auto365
description: Skill Edit Auto365 — dựng clip video sản phẩm (ô tô, đèn, phim cách nhiệt, phụ kiện…) có người dẫn nói, ra file MP4 hoàn chỉnh theo style Auto365 — chữ động theo từng từ quanh người dẫn (Anton trắng + keyword đỏ viết hoa + từ nối Playfair nghiêng), grade tối, thẻ ảnh bay, khung kính chứa ảnh/thông số có chip nguồn, phụ đề tiếng Việt, nhạc duck, -14 LUFS; tự tạo ảnh minh hoạ AI ngay trên máy khi thiếu tư liệu. Tự kiểm tra máy, tự cài thứ còn thiếu (ffmpeg, Python, thư viện, model nhận giọng) rồi dựng tới khi ra clip. Dùng khi người dùng nói "Skill Edit Auto365", "edit auto365", "style Auto365", "dựng clip", "edit clip", "edit video", "làm clip review đèn/xe", đưa đường dẫn video (.mp4/.mov) và nhờ dựng/edit, gửi kịch bản kèm clip quay người dẫn, hoặc nhờ "tạo ảnh minh hoạ / vẽ hình minh hoạ cho clip". Chạy trên macOS (Apple Silicon) và Windows (khuyên GPU NVIDIA); khung 16:9 hoặc 9:16.
---

# Skill Edit Auto365

Style dựng mặc định của xưởng Edit365 cho clip sản phẩm ô tô (đèn, phim, phụ kiện). Chốt 17/10/2026.
**Nhiệm vụ của skill: từ yêu cầu của người dùng → máy sẵn sàng → clip MP4 xong, không bắt người dùng tự cài hay tự gõ lệnh.**
Trả lời người dùng bằng tiếng Việt, ngắn, kết luận trước.

`$SK` = thư mục skill này (thường `~/.claude/skills/edit-auto365`). `$WS` = thư mục làm việc (mặc định: Mac `~/Movies/Auto365Edit`,
Windows `%USERPROFILE%\Videos\Auto365Edit`; nếu người dùng đang mở Claude Code trong một thư mục có `scripts/e365.py` + `.venv` thì `$WS` là thư mục đó).
`<python>` = `$WS/.venv/bin/python` (Mac) hoặc `$WS/.venv/Scripts/python.exe` (Windows).

## Bước 0 — Tự kiểm tra máy và cài (làm TRƯỚC mọi việc dựng, mỗi phiên một lần)
Chạy lần lượt, chỉ báo người dùng 1 dòng ở mỗi mốc ("Đang kiểm tra máy…", "Đang cài ffmpeg + Python…", "Máy sẵn sàng"):

1. **Nhận nền tảng**: `uname -s` (Darwin = Mac; MINGW/MSYS/CYGWIN hoặc lệnh lỗi = Windows — Claude Code trên Windows chạy Bash qua Git Bash).
   Mac Intel (`uname -m` = x86_64) → báo không hỗ trợ nhận giọng mlx; vẫn dựng được nếu người dùng tự gửi lời thoại.
2. **Đã sẵn sàng chưa?** Đủ cả 3 thì sang Bước 1:
   - `$WS/.venv` có python, `$WS/scripts/e365.py` tồn tại;
   - `$WS/.skill_version` trùng `$SK/VERSION` (khác → skill vừa cập nhật → chạy lại setup để chép script mới, không mất dự án);
   - `<python> $WS/scripts/check_env.py` thoát mã 0 (in "KẾT QUẢ: đủ để dựng.").
3. **Chưa → chạy setup** (tự cài, idempotent, chạy lại an toàn; báo trước "sẽ cài ffmpeg, Python 3.12 và thư viện, ~5–10 phút" rồi làm luôn,
   không hỏi từng món — người dùng đã yêu cầu skill tự cài):
   - Mac: `bash "$SK/setup.sh" "$WS"` (timeout dài, 10 phút). Thiếu Homebrew → **không tự cài được** (cần mật khẩu máy): đưa người dùng lệnh
     `! /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"` để họ tự chạy, xong chạy lại setup.
   - Windows: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$SK/setup.ps1" -WS "$WS"`. Sau khi winget cài mới ffmpeg/Python/Git,
     PATH của phiên hiện tại chưa có → chạy setup **lần 2** (setup tự nạp lại PATH); vẫn thiếu thì dùng đường dẫn đầy đủ
     (`%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe`, `py -3.12`) hoặc báo người dùng mở lại Claude Code.
4. **Sửa từng dòng THIẾU** trong `check_env.py` theo bảng "Lỗi hay gặp" ở `HUONG-DAN.md` (vd. thiếu cuBLAS/cuDNN → pip install; không có GPU NVIDIA →
   chấp nhận chạy CPU, đặt `E365_HW=none`, báo người dùng sẽ chậm hơn). Chạy lại `check_env.py` tới khi đạt. Lỗi lặp lại 2 lần cùng chỗ → dừng, báo
   người dùng nguyên văn dòng lỗi + việc họ cần làm, không lặp vô hạn.
5. **Chạy thử ra clip** nếu `$WS/.e365_ready` chưa có hoặc khác phiên bản: `cd "$WS" && <python> scripts/demo_project.py`
   (1–3 phút; lần đầu tải model nhận giọng ~1,6 GB — báo trước). Ra file MP4 + "máy SẴN SÀNG" là xong Bước 0.

## Bước 1 — Nhận việc
- Người dùng đưa file/thư mục video ở ngoài `$WS` → tạo dự án `<python> scripts/new_project.py <Ten> --no-open`, **chép** (không di chuyển) clip vào
  `input/`, ảnh/b-roll vào `insert/`. Tên dự án ngắn, không dấu.
- Thiếu thông tin quyết định (tỉ lệ 16:9 hay 9:16, kênh đăng, có kịch bản không) → hỏi gộp 1 lần; cái gì có mặc định thì tự chọn và nói ra
  (mặc định: tỉ lệ theo nguồn, fps theo nguồn, không end card cho TikTok).
- Điền `brief.md` theo những gì biết.

## Bước 2 — Dựng (đọc `references/` trước khi viết build)
Đọc: `references/style.md` (nhận diện style) → `references/quy-trinh.md` (quy trình bắt buộc, CPU, luật nội dung) → `references/loi-da-gap.md` → `references/ky-thuat-pro.md` (kỹ thuật dựng/màu/chuyển động/3D học từ AE, Premiere, Resolve, Blender — 28/11/2026).
1. **Soát nguồn**: `<python> scripts/qc.py <file>`, contact sheet 1 fps `<python> scripts/contact_sheet.py <out.jpg> <file> 1 6` rồi **xem ảnh**;
   tìm lỗi video AI (tay, chữ, logo méo) → cắt hình giữ tiếng, phủ insert. Ghi danh mục tư liệu vào `brief.md`.
1b. **Che biển số (bắt buộc khi thấy biển)** (anh chốt 19/11/2026): mọi cảnh thấy biển số — xe chính và xe khác nếu đọc được, kể cả số sơn trên
   thân xe van — đều che **trước khi dựng**, trong đúng khoảng nguồn được dùng. Chép `scripts/bienso/*` vào `projects/X/work/plates/`, chạy tại đó:
   `sheet.py <n>…` (tìm clip có biển, **xem ảnh**) → `grid.py`/`fine.py` (đọc toạ độ 4 góc ở 1 khung mồi) → điền `tracks.py`
   (id, clip, giây mồi, 4 góc, khoảng giây nguồn, `plate`|`patch`, độ mềm cho xe nền mất nét) → `track.py <id>…` (bám LK flow + homography)
   → `render.py <n>…` → `insert_bs/`, `input_bs/` (cùng độ phân giải/fps/số khung, giữ tiếng) → `qc.py <id>…` và **xem ảnh** tới khi không lộ chữ, tấm che
   không trôi. Kiểu che: biển trắng trơn bo góc, viền xám mảnh, rộng hơn biển ~8 %, màu trắng theo ánh sáng tại chỗ, có nhiễu hạt; số sơn trên thân xe →
   `patch` (tô màu thân xe lấy theo hàng). `build.py` (hàm `BS()`) tự dùng bản `_bs` cho hình — mốc, đo rung, tiếng giữ nguyên; CapCut cũng nhận bản đã che.
   Khoảng cần che lấy từ `shots_of()` (khúc người nói `sync` → che hết khúc keep). Dò tự động (gói ONNX) chưa cài được → chấm tay 4 góc.
2. **Transcript**: `<python> scripts/transcribe.py <file> <dự án>/work/words.json`, hiệu đính tay tên sản phẩm, W/K/lm, cos/pha
   (bảng lỗi nhận giọng trong `quy-trinh.md`); từ không chắc → hỏi người dùng. Gợi ý phụ đề: `scripts/words_to_caps.py`.
3. **Nghe lại, bỏ LẶP / VẤP (tự làm, không đợi người dùng nhắc)**:
   `<python> scripts/stutter.py <dự án>/work/words.json --audio <file nguồn> --out <dự án>/work/cuts.json` — **bắt buộc `--audio`** (nghe sâu).
   Lý do (lỗi Corolla Cross v2, 18/11/2026): whisper nhận cả clip **gộp các lần nói lại thành một** và kéo dài 1 từ ~2 s để che
   ("theo em thì mức độ ưu, theo em thì…" chỉ còn "theo em thì…") → đọc transcript thường KHÔNG thấy lặp. Nghe sâu = dò từ bị kéo dài / khoảng hở
   còn tiếng nói, nhận giọng riêng đoạn đó, lộ ra lời bị giấu.
   → tìm từ/cụm nói lặp liền nhau và **nói lại** (cụm lặp sau vài từ nói hỏng) (**giữ lần cuối**, cắt các lần trước), tiếng đệm "ờ/à/ừm" (whisper hay ghi "ờ…" thành "ở,"), nói cụt rồi nói lại,
   ngừng > 0,6 s. **Nghe lại từng chỗ** (cắt `-ss/-t` rồi nhận giọng lại) trước khi chốt; lặp có chủ ý ("rất rất sáng") thì giữ.
   Chỗ chốt cắt → đưa vào `cuts` của đoạn; cảnh người nói đặt `sync=True` để hình nhảy theo tiếng.
   **Mỗi mối cắt trong cảnh người nói phải TRÁM** bằng `covers` (insert/animation khớp lời: ảnh hộp, sản phẩm, b-roll, thẻ thông số; ảnh tĩnh tự zoom chậm),
   ~2 s quanh mối cắt (`COVER`, 1,5–3 s). Không khai báo đủ `covers` → build **tự lấy tư liệu có sẵn** (ảnh/clip trong `insert/`, xoay vòng); dự án không có insert nào → **punch-in**
   (đổi cỡ khung người nói ngay mối cắt, che cú nhảy hình). Ưu tiên chọn tay insert khớp lời; thiếu thì **tạo ảnh minh hoạ** (mục Hình minh hoạ bên dưới).
4. **Viết `work/build.py`** từ `scripts/build_template.py` (new_project đã chép sẵn): `SEGS` (keep / shots / caps / kin), `NAME`, `W,H,FPS`,
   `THEME="dark"`. Học cách dựng từ `examples/`.
   - **Giọng tự lọc tạp âm theo từng file** (`DENOISE="auto"` mặc định từ 1.6, anh chốt 19/11/2026: lọc siêu mạnh hết bị **méo tiếng**):
     đo nền ồn mỗi file → giới hạn suy giảm DeepFilterNet = nền ồn + 52 dB (kẹp 0–28 dB), post-filter/gate nhẹ chỉ khi ồn nhiều; còn ồn nhẹ cũng được.
     Build in mức đã chọn cho từng file. Anh chê còn ồn/méo → dịch mục tiêu -52 dBFS. `"strong"`/`"soft"` vẫn còn. Lọc 1 file lẻ:
     `<python> scripts/denoise.py <file> --auto`. Không chạy 2 lượt.
   - **Nhạc tự chọn** (`MUSIC="auto"`): nhạc người dùng bỏ vào `assets/music` thắng; không có thì bộ Mixkit có giấy phép (setup đã tải),
     chọn theo mood `"auto:tech|drive|groove|warm"` (công nghệ/thông số · chạy xe đêm · thi công cận · khách hàng/kết vui), nối vòng có hoà âm,
     duck theo giọng. Báo tên bài + giấy phép khi giao.
   - **Chữ pop up**: hiện mượt (mask 0,55 s), **đứng yên ≥ 1,2 s** (`Word.HOLD_MIN`), ra mượt 0,35 s; không lên/xuống đột ngột.
     Build báo lỗi nếu chữ không đủ thời gian đứng trong đoạn → cho hiện sớm hơn hoặc gộp dòng, không rút thời gian đứng.
   - **Rà minh hoạ mức HIGH** (anh chốt 19/11/2026): lập bảng câu thoại → cảnh; câu nào nói **tính năng / hiệu quả** (giảm nhiệt, chống UV, cản nhiệt,
     riêng tư, tầm nhìn đêm), **thông số** hay **vị trí dán** (kính lái / sườn / hậu / cửa sổ trời) đều có cảnh **minh hoạ chân thực + animation** (theo luật mặc định bên dưới)
     **Thà thừa còn hơn thiếu.**
   - **Style minh hoạ (từ 1.6, anh chốt 19/11/2026, áp cho mọi dịch vụ)**: ảnh render **realistic KÍN KHUNG, sáng sủa** (showroom/xưởng sáng có
     đèn đỏ, đường nắng, nội thất sáng — **không phông trắng trơn, không mảng trắng chừa chữ**), tone brand **đỏ–trắng–đen** kiểu 3M, xe trắng;
     1 vệt đỏ mảnh chân khung; lời có số → panel trắng header đỏ có thanh đo (`fx_light.panel_bar`).
   - **Cách minh hoạ tính năng phim — LUẬT MẶC ĐỊNH (1.6.11, anh chốt 24/11/2026: "bỏ hẳn" mũi tên và tracking 3D, áp MỌI clip; luật này THẮNG khi
     gộp bản GitHub)**. Mẫu: `examples/anim_thuc/scenes_vf6.py` + `lib3d.py` (chép cả hai vào `work/anim_light/`, đổi ảnh nền + đa giác kính + mốc lời).
     · **CẤM**: mũi tên (`fx_light.heat_waves`, `reflect`); tracking 3D (máy quay ảo xoay yaw/pitch, lưới tổ ong, vòng sóng, chùm tia có lõi `lib3d.ray`,
       viền/vạch bám theo kính như `fx_light.outline`, mép phim đỏ của `film_sweep`); khiên (`shield`) luôn đi kèm mũi tên nên cũng không dùng.
     · **Nền = khung THẬT 4K của chính chiếc xe trong clip** (trích từ nguồn quay, chọn khung nét, đủ sáng, đúng kính đang nói); không có khung hợp mới dùng
       ảnh render/AI. Soát nền: người, biển số (kể cả xe nền), số điện thoại dán trên xe → zoom cắt bỏ hoặc làm mờ.
     · **Máy chỉ tiến chậm** (zoom ≤ ~0,07 trong cảnh, `yaw=(0,0)`, `pitch=(0,0)`); mọi mặt nạ kính đi theo đúng phép zoom đó.
     · **Nắng / nóng** = nắng khối mềm rộng (`shafts`), loá nắng cắt theo kính (trần xe chỉ hắt nhẹ ~14 %), mảng nắng trên taplo, ám vàng tăng dần,
       rung hơi nóng chỉ bên trong vùng kính. **Có phim** = phim phủ dần (mép mềm) làm kính từ loá sáng về màu thật/sậm hơn, nắng dịu theo, rồi 1 vệt bóng lướt (`glass`).
     · **Khớp lời**: lập bảng chữ → giây timeline từ transcript; hiệu ứng xảy ra đúng chữ, đổi góc đúng lúc MC gọi tên vị trí kính (kính sườn → kính lưng).
     · Dựng 2× (3840×2160) rồi thu `INTER_AREA`, x264 crf 12, soi khung 100 %; `L.encode` tự song song + RTX (đo thật 6 cảnh 4K: ~8 phút).
     Clip đặt trong `work/anim_light/` → chữ kin tự đổi theme **"paper"** (chữ đen, keyword hộp đỏ chữ trắng); đoạn người dẫn giữ chữ trắng.
     (Mặc định theo bản GitHub, anh chốt 24/11/2026. Có sẵn theme "bold" — trắng viền tối, góp ý VF6 — bật bằng `LIGHT_THEME=bold` / `THEME="bold"` khi anh yêu cầu.)
     Không có khung thật phù hợp mới tạo ảnh nền: Codex nếu có; **máy không có Codex → `scripts/gen_image.py`** (RTX 4060: ~6 s/ảnh, chạy tuần tự vì chung GPU với fast3d), prompt "photorealistic full-frame, bright, red/white/black accents, no text/logo/plate", đo kính bằng lưới 100 px, preview 6 khung/cảnh.
   - **Tăng tốc RTX (từ 1.6.5, anh chốt 20/11/2026)**: `scripts/fast3d.py` — `over()` trộn lớp + `cv2.GaussianBlur` lớn chạy trên GPU (CuPy, setup tự cài
     `cupy-cuda12x[ctk]` khi có NVIDIA; không có GPU → CPU, kết quả như nhau) và `encode_parallel(out, n, "<module>", "<hàm khung>")` chia khung cho
     nhiều tiến trình (số = `e365.auto_par`, theo trần 80 % máy) rồi nối khúc không nén lại. Đo thật: cảnh ảnh thật 4K 144 khung **9 phút → 44 giây**.
     Thư viện cảnh dùng `over = FX.over; FX.patch_cv2_blur()` và `encode = FX.encode_auto` (xem `examples/anim_thuc/lib3d.py`): **mọi cảnh tự render
     song song + RTX**, không cần sửa từng cảnh; hàm khung phải ở cấp module (lambda/hàm lồng → tự chạy tuần tự). `FX_SERIAL=1` ép tuần tự.
   - **Áp tăng tốc cho mọi bước render (1.6.7)**: minh hoạ nền sáng `fx_light.encode` → cũng qua `encode_auto` (song song); che biển
     `bienso/render.py <n1> <n2> …` → nhiều clip chạy song song (kẹp 3 vì GeForce giới hạn phiên NVENC); chữ MOV cho CapCut → gom lại render
     song song `PAR` luồng (thử 12 dòng: 1,8 s → 0,5 s, giống hệt bản tuần tự); dựng đoạn → song song `auto_par` + chỉ dựng lại đoạn đổi.
     Thoại không nói số → cảnh không có số/thanh đo.
   - **Hình minh hoạ: dùng tư liệu có sẵn trước** — ảnh/clip trong `insert/`, b-roll, frame đẹp trích từ chính clip (ảnh hộp, sản phẩm, cận chi tiết).
     **Thiếu → tự tạo ảnh minh hoạ bằng AI chạy trên máy** (`scripts/gen_image.py`, SDXL-Lightning, miễn phí, không cần tài khoản; không cần hỏi từng lần).
     Kiểm `<python> scripts/gen_image.py --check`; báo THIẾU → `<python> scripts/gen_image.py --install` (lần đầu ~10 GB, 10–30 phút — báo trước, chạy nền).
     Cài không được (không mạng, hết ổ) → không coi là lỗi, dựng tiếp bằng tư liệu có sẵn và báo người dùng.
     Cách tạo (chạy trong `$WS`, ra `<dự án>/insert/ai/`, mỗi ảnh ~5–20 s trên RTX 4060):
     `<python> scripts/gen_image.py projects/X/insert/ai/<ten>.png "<prompt tiếng Anh>" --ar 16:9|9:16 --n 3 [--look dark|clean|flat|none] [--ref anh.png --strength 0.55]`
     · **Prompt tiếng Anh**, cụ thể: chủ thể + bối cảnh + góc máy + ánh sáng (vd. *"close-up of a car headlight lens at night, rain drops, side view"*).
       **Luôn ghi rõ màu xe + "modern"** (không ghi thì `dark` hay ra xe đỏ / xe cổ). Xe thường có **logo giả** trên lưới tản nhiệt → chọn góc
       ngang/sau, `--ref` frame thật, hoặc crop/che logo trước khi dùng.
       Script tự thêm đuôi style (`--look dark` mặc định = studio tối, viền đỏ nhẹ, hợp grade Auto365; `flat` = đồ hoạ phẳng cho khái niệm/sơ đồ) + "no text".
     · `--n 3` tạo 3 phương án (seed liền nhau) → **xem cả 3**, chọn 1; không đạt thì đổi prompt/seed, tối đa ~3 lượt rồi chuyển sang tư liệu có sẵn.
     · `--ref` (ảnh mẫu: frame trích từ clip, ảnh sản phẩm) + `--strength` 0,35–0,7 (thấp = giống ảnh mẫu hơn) để vẽ lại bối cảnh/ánh sáng theo hình thật.
     · Ảnh ra đã phóng lên 1920x1080 / 1080x1920 (độ nét vừa) → dùng như insert tĩnh (build tự zoom chậm), card, nền mờ; không phóng to cận mặt.
     · Dùng cho: khái niệm/tình huống (đi đêm mưa, đường đèo, nắng gắt trong cabin), nền, hình nhấn cảm xúc, minh hoạ cơ chế đơn giản.
       **Không** tạo: hộp/thông số, sản phẩm thật, vệt sáng/beam, ảnh trước/sau, xe khách, logo/thương hiệu, người thật nhận ra được, chữ trong ảnh
       (cần chữ → vẽ bằng `e365`/Pillow chồng lên).
     · Soát ảnh (tay/ngón, xe méo, bánh xe, đèn lệch, chữ giả, logo giả) — lỗi thì bỏ. Ghi vào `brief.md` mục "Ảnh AI": file, prompt, seed
       (đã có trong `<ten>.json`); khi giao **báo ảnh nào là AI**; cảnh dùng ảnh AI gắn nhãn nhỏ "Ảnh minh hoạ".
     · Codex CLI (nếu máy có và đã đăng nhập) là đường thay thế khi cần ảnh khó: trong `<dự án>/insert/ai/` chạy
       `codex exec --skip-git-repo-check -s workspace-write [-i ref.png] -- "<prompt tiếng Anh>, 16:9 (hoặc 9:16), no text. Save as <ten>.png in the current directory." < /dev/null`
       (`-i` phải trước `--`; ~1–2 phút/ảnh). Không có Codex → bỏ qua, không cài, không hỏi.
   Mọi mốc cắt, chữ, vị trí, âm lượng nằm trong script; sửa = sửa script rồi chạy lại.
   - **Rung (tự làm)**: shot chèn để giây nguồn `None` → build tự chọn khúc **ít rung nhất** của clip (bỏ 0,5 s đầu lúc bấm máy;
     lia/dolly đều không tính là rung — `scripts/shake.py`); chèn rung → build chặn, chỉ clip + giây.
     **Không tự chống rung** (người dùng chốt 18/11/2026: tự bấm chống rung trong CapCut); cảnh người nói rung → build chỉ in mốc để báo người dùng.
     Soát nhanh cả thư mục: `<python> scripts/shake.py 2.5 <dự án>/insert/*.mp4`.
   - **Tận dụng nguồn quay, không chèn sơ sài**: mỗi 2–4 s một shot chèn khớp lời (nhiều góc, nhiều khúc từ các clip đã quay — một clip dài
     dùng được nhiều khúc khác nhau); người nói liền mạch ≤ `MC_MAX` (8 s) — quá thì build chặn. Mở clip vẫn thấy người dẫn.
   - **Trình bày (học từ mẫu, KHÔNG lạm dụng — mỗi kiểu vài lần/clip, ưu tiên hình quay thật)**:
     · **card**: `sh(o, "insert/x.mp4", None, card=dict(chip="F10 Turbo V2 · 4300K · cos", side="left"))` — cảnh quay trong khung bo góc ~58 %
       trên nền mờ tối của chính nó, chip nhãn góc trên trái, chữ lớn phía đối diện bằng `kin`: từ nối nghiêng (`it`, vd. *phiên bản*) + số/keyword
       đỏ đậm (`k`, vd. **4300K**). Dùng cho câu nêu thông số / phiên bản / so sánh.
     · chữ lớn keyword đỏ + từ nối nghiêng quanh người dẫn; zoom vào thông số in trên hộp (bằng chứng) kèm chip nguồn.
     · Ý tưởng thêm từ các style trong máy (`styles/` của xưởng: Auto365, MagentX, Bàn ảnh; skill luancut/papercut/seecut) — chỉ mượn khi hợp lời.
5. **Nháp để rà = 720p** (anh chốt 18/11/2026): `cd "$WS" && <python> projects/X/work/build.py` → `output/<NAME>_<ratio>_v<n>_nhap720p.mp4`
   (vẽ thẳng 1280x720). Toạ độ/cỡ chữ trong SEGS luôn viết theo khung thiết kế 1920x1080 (9:16: 1080x1920), build tự quy đổi.
   Soát tự động phải qua: tràn khung, đè phụ đề, **chữ đè đầu/vai người** (YuNet, `FACE_CHECK`), mối cắt chưa trám, chữ không đủ thời gian đứng,
   **chèn rung**, **người nói liền mạch quá lâu**. Contact sheet bản nháp → **xem ảnh**; **`<python> scripts/stutter.py --check <bản nháp>`** phải ĐẠT
   (CHƯA ĐẠT → thêm vào `cuts`, xuất `VER` mới). Gửi bản nháp cho người dùng duyệt. Bước dự kiến > 5 phút → báo trước.
6. **Duyệt xong → ĐƯA VÀO CAPCUT qua CapCut MCP (không xuất file ghép)** — quy trình cố định sau MỖI clip (anh chốt 19/11/2026):
   gửi nháp 720p → **hỏi duyệt** → chỉ khi người dùng nói **đã duyệt** mới đưa vào CapCut; **KHÔNG tự đưa** khi chưa duyệt.
   CapCut MCP đăng ký trong Claude Code tên `capcut` (tool `mcp__capcut__*`; Windows máy này: `Documents\ChatGPT\Edit Video\.tools\capcut-mcp-windows`,
   `claude mcp list` phải thấy `capcut ✔`; chưa có → `claude mcp add capcut --scope user -e CAPCUT_MCP_DRAFT_ROOT=… -- <…/.venv/Scripts/capcut-mcp.exe>`
   theo khai báo `[mcp_servers.capcut]` trong `~/.codex/config.toml`). `capcut_export.py` tự tìm thư viện MCP từ khai báo đó. Các bước:
   1. `capcut_projects` (contains=<tên>) → chọn project đích: project người dùng nêu / đang mở; chưa có → nhờ người dùng tạo 1 project trống
      trong CapCut và đặt tên (MCP không tạo được project mới). Project đã có nội dung → hỏi trước rồi mới dùng `CAPCUT_CLEAR=1` (bản cũ được sao lưu).
   2. `capcut_probe`: `running_pids` phải rỗng — CapCut đang mở thì **nhờ người dùng tắt CapCut** (CapCut ghi đè project khi đóng);
      không tự kill, **không bao giờ dùng `force` save**.
   3. `CAPCUT="<tên project>" <python> projects/X/work/build.py` (dùng cache đoạn đã render, không render lại). Track:
   **MC** (clip người dẫn đã cắt lặp/vấp, **tắt tiếng**, chạy liền bên dưới) · **CHÈN** (nguồn chèn gốc, zoom = keyframe; cảnh card = clip dựng sẵn) ·
   **CHỮ 1..n** (chữ animation Claude vẽ, MOV ProRes 4444 trong suốt — **không dùng chữ CapCut, không phụ đề**) · **VOICE** (giọng MC + voice off đã lọc tạp âm,
   **tách theo từng khúc keep** — mỗi khúc 1 clip trỏ vào file giọng ĐẦY ĐỦ của nguồn (đã lọc, cùng mức như bản mix), điểm vào = mốc keep, khớp clip MC →
   người dùng kéo dài được cả MC lẫn giọng nếu lỡ cắt mất chữ; **không xuất 1 file voice liền** (anh chốt 19/11/2026; build `voice_pieces()`)) · **NHẠC** (đã duck theo giọng) · **SFX** (nếu có).
   Không tự thêm chuyển cảnh/hiệu ứng/filter CapCut (người dùng tự thêm).
   4. Soát bằng MCP: `capcut_timeline` (đủ track, tổng thời lượng khớp nháp, MC tắt tiếng) + `capcut_frame` 3–4 mốc (mở, giữa, cảnh chữ, kết) → xem ảnh.
   5. Mở lại CapCut cho người dùng (Windows: shortcut `CapCut.lnk` trên Desktop; Mac: `open -a CapCut`) và báo tên project để mở.
   Chỉ khi người dùng đòi file ghép: `FINAL=1 VER=n` → 4K HEVC (3840x2160 / 2160x3840).

## Typography kinetic hook (từ 1.7.1, anh giao học mẫu `D:\Teaser AES Turbo BM DLB\Typo` — 04/12/2026)
Chi tiết `references/typography.md`, code `scripts/typo_hook.py` (bổ sung, giữ nguyên `e365.Word`/pill3m/phụ đề).
- **Khối hook xếp tầng** 3–6 dòng, mỗi dòng một vai và một họ chữ: `big` Anton rất to (halftone nhẹ) · `kick` Barlow Condensed nghiêng ·
  `serif` Playfair Black Italic · `script` Pacifico viết dần · `space` giãn ký tự; trang trí `box` hộp quét ngang · `tag` sticker nghiêng đè GÓC ·
  `circle` vòng vẽ tay · `num` số đếm lên · `ring`/`underline` nét vẽ dần. Vào so le ~0,13 s, cả khối xong < 1 s, đứng ≥ 1,2 s, đẩy chậm 3 %.
- Dùng cho hook mở clip, tiêu đề chương, câu "đinh"/hiểu lầm, số liệu đã xác nhận, CTA, teaser/highlight; 2–5 khối/clip, không lặp công thức liền nhau
  (8 công thức `T.recipes()`). Không thay chữ pop up theo từ quanh MC và phụ đề.
- Anh duyệt hết 8 kiểu + 3 bảng màu (04/12/2026): **em tự chọn linh hoạt theo từng clip** cho đẹp và hợp nhất — `auto365` (trắng/đỏ/đen) cho clip MC sản phẩm,
  `glv` cho kênh GLV, `neon` (như mẫu) được dùng cho teaser/highlight/clip sôi động. Xuất MOV ProRes 4444 trong suốt → track CHỮ CapCut.
- Luật cũ thắng mẫu: chữ hở ≥ 0,25 × cỡ (`Card.check`), sticker không che lõi chữ, không glow/viền tách màu/chuyển cảnh mặt nạ sao-hoa,
  "3M" → logo 3M tự động, `num` chỉ số đã xác nhận + chip nguồn, chữ đủ ý theo lời MC.

## Kỹ thuật pro (từ 1.7.0, anh giao học AE / Premiere / Resolve / Blender / 3ds Max / SketchUp — 28/11/2026)
Chi tiết + bảng "muốn X → dùng gì" ở `references/ky-thuat-pro.md`; gu Auto365 luôn thắng (không mũi tên, không glow/flare, không máy quay ảo xoay).
- **Màu (Resolve)**: soát `FX.scopes(clip, out.png, at=…)` 3–4 shot đại diện rồi XEM ảnh; 2 clip lệch tông → màu riêng từng shot
  `sh(..., grade=FX.shot_match(khung_shot, khung_mẫu))` (`mode="luma"` mặc định; `"rgb"` chỉ khi cùng chủ thể); chỉnh tay `FX.grade(exposure, contrast, temp, saturation, lut_file)`.
  Nguồn log (D-Log M) → LUT hãng trước. (`import fx_pro as FX`)
- **Chuyển động (AE)**: mọi chuyển động có ease (`FX.ease`/`FX.kf`: vào `"out"`, ra `"in"`, đẩy máy `"easy"`), phần tử nhiều thì so le 2–4 khung (`FX.stagger`),
  vật bay nhanh có `FX.motion_blur`.
- **Ghép lớp (AE/Nuke)**: vật ghép VÀO cảnh (sản phẩm tách nền, render 3D) → `match_color` → `soft_shadow` → `light_wrap` → `match_grain` → `comp`;
  thẻ/card/panel nằm TRÊN cảnh → chỉ `soft_shadow` (+ `match_grain`), không light wrap/khớp màu (mép quầng xám, ảnh đêm bạc — thử 28/11/2026).
- **Ống kính**: `rack_focus` (nhấn sản phẩm khi MC nói), `halation` ≤ 0,15 cho đèn pha/nắng loá, `vignette` ≤ 0,25.
- **3D (Blender 4.5 LTS headless, Cycles OptiX trên RTX)**: chỉ khi hình thật không diễn tả được (cấu trúc lớp phim, cơ chế bên trong, sản phẩm có file 3D) — `references/blender-3d.md`.
  `<python> scripts/blender3d.py --check` / `--install` (portable vào `$WS/tools/blender`); cảnh `film_layers` (cấu trúc lớp phim, tấm nằm/đứng, ghi `layers.json`
  để vẽ nhãn tiếng Việt bằng e365 đúng vị trí từng lớp) · `turntable` (nạp .glb/.obj/.fbx/.stl, xoay ≤ 40°). Đo thật 1080p: ~1,8–2,5 s/khung (3 s clip ≈ 2–3 phút).
  Nền trong suốt (`--alpha`, shadow catcher) → MOV ProRes 4444 ghép lên khung thật theo mục ghép lớp; ghép nền tối dùng `--samples 64`. Render 3D không chứa chữ.
- **Dựng (Premiere/Resolve)**: cắt theo hành động, J/L-cut ở chuyển đoạn lớn, xen cỡ cảnh, giữ trục 180°.

## Rà bổ sung cảnh minh hoạ sau mỗi bản nháp (từ 1.6.4, anh chốt 20/11/2026 — Everest v5→v6 thêm 8 cảnh)
Dựng xong nháp có minh hoạ → **tự rà lại toàn bộ lời thoại** tìm câu nói về tính năng / hiệu quả / tầm nhìn / riêng tư / cảm giác trong xe /
hiểu lầm ("càng tối càng mát?") / vị trí kính mà hình đang **chỉ là cảnh thi công chung chung** → lập bảng đề xuất gửi anh:
`# | mốc | lời thoại | cảnh minh hoạ đề xuất`, chia **🔴 nên làm** (ý chính: hook, so sánh mã phim theo vị trí kính, riêng tư, đánh đổi tầm nhìn đêm)
và **🟡 làm thì tốt** (nắng chói, lái đêm, màu phim ≠ cách nhiệt, khoang dịu lại); **không** thay cảnh quay thật đang làm bằng chứng
(phân tầng màu kính thật, thông số in trên hộp). Kèm ước lượng thời gian (Codex ảnh ~2–3 phút/ảnh, ≤3 song song — hoặc gen_image ~6 s/ảnh trên máy; viết + preview;
render song song; dựng lại chỉ đoạn đổi) → anh chọn số cảnh → làm.
- Cảnh mới **thay shot chèn** ở đúng câu (đặt bằng `o_()`), **không** thay cảnh người dẫn nói (sync), không phá shot đã ghim vùng che biển.
- Độ dài cảnh = đúng khoảng shot bị thay; nắng/phim phủ kính đúng mốc chữ/số của lời.
- Ảnh nền mới tên riêng (`real/n_*`, `real/m_*`), tránh 2 cảnh cùng ý/cùng ảnh đứng gần nhau.
- ≥ 5 cảnh → chia agent theo mục dưới. Bản mới → **dòng thời gian CapCut mới** (không sửa dòng anh đang chỉnh).
- Danh mục cảnh đã có (dùng lại ý, đổi ảnh/xe): truyền sáng % · loại bỏ năng lượng % · riêng tư % · đa lớp + nano · UV 99,9 % · hồng ngoại % ·
  càng tối ≠ càng mát (2 kính split) · top view 2 mã phim theo vị trí · gia đình ghế sau nắng kính hông · gương đêm qua kính sườn ·
  nắng chói kính lái · đường đêm qua kính lái · phim tối/sáng cùng chặn nhiệt · khoang lái dịu lại · cửa sổ trời.

## Chia việc cho subagent (từ 1.6.3, anh chốt 20/11/2026)
Việc dài (> ~15 phút: nhiều cảnh minh hoạ, che biển nhiều clip, dựng + CapCut) → **giao subagent chạy nền**, phiên chính chỉ điều phối và báo anh.
Nhiều cảnh minh hoạ (≥ 5) → **sinh thêm subagent chạy song song**, chia theo cảnh để không giẫm nhau:
- **Agent A (tích hợp)**: cảnh chính + mọi sửa `work/build.py`/thư viện chung + dựng nháp + CapCut. Chỉ A được sửa build và thư viện dùng chung (không phá API đang import).
- **Agent B, C… (cảnh phụ)**: mỗi agent một file cảnh riêng (`work/anim_light/scenes_b.py`…), ảnh nền thư mục riêng (`real/m_*`), xuất mp4 tên riêng;
  **chỉ ĐỌC** `build.py` (đo độ dài shot theo câu thoại bằng `o_()`/`src2out`). Xong ghi file hẹn `work/anim_light/B_DONE.txt`
  (`tên | đoạn | mốc nguồn | độ dài s | số khung | câu thoại`). A chờ file hẹn rồi mới ghép + dựng.
- Phân công đổi giữa chừng → nhắn agent đang chạy (SendMessage) phạm vi mới trước khi sinh agent mới.
- **Codex tối đa 3 lệnh song song tính chung mọi agent**; `gen_image.py` (chung 1 GPU) chỉ 1 agent chạy tại một lúc; trần CPU 80% máy vẫn áp chung (cpu_watch canh cả máy).
- Mỗi agent tự QC ảnh/preview/crop 100 % phần của mình; A soát contact sheet bản dựng cuối. Phiên chính đọc báo cáo, xem sheet, báo anh ngắn.

## Luật anh chốt 20/11/2026 (Geely EX2, VF6 x 3M — chi tiết trong `references/loi-da-gap.md`)
- **Khung sạch**: soát ảnh đầu + giữa mỗi shot; rác/người/xe lạ trong cảnh MC, thi công trong xưởng → crop `z≈1.18–1.45`, dồn `c` về xe/MC.
  Cảnh xe hoàn thiện **ngoài đường giữ nguyên khung** (crop xấu) → lẫn rác thì đổi khúc khác.
- **Keyword pop up đỏ**: mỗi câu có ý chính (số, mã phim, công đoạn, lợi ích) → 1 dòng `k` đỏ riêng, chữ nối nhỏ dòng trên cùng cột; phụ đề `kcolor=E.RED`.
- **Soát biển trước khi gửi nháp**: khung đầu + cuối mọi shot đã chọn, kể cả xe nền, xe nhìn qua kính.
- **Thông số 2 mã phim** → bảng so sánh kính (MOV trong suốt) + chip nguồn; hình nền khớp vị trí kính đang nói.
- **Chữ xếp chồng trong đồ hoạ không được dính sát** (anh góp ý 21/11/2026: "So sánh / MÃ PHIM" trên bảng): tiêu đề 2 tầng, nhãn bảng,
  chú thích → xếp bằng `E.text_stack` (đo hộp chữ thật, có dấu tiếng Việt, hở 0,32 × cỡ chữ); đặt baseline tay thì phải qua
  `E.check_text_gap` (hở ≥ 0,25 × cỡ chữ). Chữ hoa có dấu (Ã Ấ Ổ Ữ…) cao hơn chữ thường — luôn soát ảnh phóng to vùng chữ trước khi gửi.
- **CapCut**: track chính (MC) **liền mạch** — `capcut_export` tự chuyển cảnh voice off xuống track chính khi không có nền (1.6.9);
  shot voice off không sync luôn vào CHÈN. Sau xuất soát `capcut_timeline` tìm khoảng trống hình. MOV cắt gọn: `scale = max(w/1920, h/1080)`.
  Sau `capcut_save` đồng bộ bản `Timelines/<id>/draft_content.json`.
- **Góp ý clip đã vào CapCut → sửa tại chỗ qua MCP** (chỉ phần góp ý, script riêng `work/fix_<ngày>.py`), không chạy lại `CAPCUT=… build.py` đè lên phần anh chỉnh tay.

## Bước 3 — Giao
- Mở thư mục chọn sẵn file: Mac `open -R <file>`, Windows `explorer.exe /select,"<file theo dạng C:\...>"`.
- Báo 3–5 dòng: mạch dựng, chỗ cắt vì lỗi, thông số đã dùng + nguồn, phần tạm (nhạc/CTA), từ cần soát.
- Người dùng góp ý → sửa `build.py`, render lại đúng đoạn (`build.py 03`), xuất `VER` mới.
- Đã đưa vào CapCut: báo tên project + các track; nhắc mở CapCut để thêm chuyển cảnh/hiệu ứng nếu muốn.

## Luật không thương lượng
Không bịa thông số (chỉ lời đọc đã xác nhận / in trên hộp / fact sheet, kèm chip nguồn). Ảnh AI chỉ minh hoạ, không làm bằng chứng
(hộp, beam, trước/sau, xe khách phải là ảnh thật — thiếu thì xin). Không gắn nhiệt độ màu khi chưa xác nhận. Không nhạc/SFX không rõ giấy phép.
Trần CPU **80% tổng máy** (E365_CPU, anh chốt 20/11/2026 — tính theo % máy, không theo số luồng); số đoạn render song song **tự tính** `e365.auto_par()` = luồng × 80% / 4 (i7-14700K → 6, Mac M 10 nhân → 2; ghi đè bằng PAR); `e365.start_cpu_watch` canh trần.

## Code
| File | Vai trò |
|---|---|
| `setup.sh` / `setup.ps1` | Cài + tạo `$WS` (Mac / Windows), idempotent |
| `scripts/check_env.py` | Kiểm tra máy, thoát mã 1 nếu còn THIẾU |
| `scripts/demo_project.py` | Chạy thử trọn quy trình ra 1 clip, ghi `.e365_ready` |
| `scripts/e365.py` | Thư viện: `VReader` (tự chọn videotoolbox / NVDEC / CPU), `Encoder`, `Word`/`layout_line` (chữ động, chống tràn), `cap_img` (phụ đề), `check_layout`, `rounded`/`with_shadow`/`cta`/`soft_bg`, `cut_voice`/`loudness`/`final_mix`/`mux`, `STYLES["dark"]` |
| `scripts/build_template.py` | Mẫu build 1 dự án: SEGS → render tuần tự có cache → âm thanh → bản giao |
| `scripts/transcribe.py`, `words_to_caps.py` | Nhận giọng tiếng Việt từng từ (Mac mlx-whisper / Windows faster-whisper CUDA), gợi ý phụ đề |
| `scripts/denoise.py` | Tự cài DeepFilterNet 0.5.6 (kiểm SHA-256) + lọc tạp âm giọng (`--auto` theo nền ồn từng file / siêu mạnh / `--soft`) |
| `scripts/typo_hook.py` | Typography kinetic hook: Card xếp tầng (big/kick/serif/script/space/box/tag/circle/num), 3 bảng màu, logo 3M tự thay, `check`, xuất MOV alpha / preview, `--demo` 8 công thức |
| `scripts/fx_pro.py` | Kỹ thuật pro: ease/kf/stagger/spring, motion_blur, match_color/light_wrap/grain/match_grain/soft_shadow/comp, rack_focus/vignette/halation, grade/shot_match/lut/scopes (`--selftest`) |
| `scripts/blender3d.py` + `scripts/blender/` | 3D thật bằng Blender headless: `--check`/`--install`/`render`, cảnh `film_layers`, `turntable` (studio sáng, PBR, AgX, OIDN) |
| `scripts/fast3d.py` | Tăng tốc minh hoạ: trộn lớp + làm mờ trên RTX (CuPy), render chia khung nhiều tiến trình |
| `scripts/fx_light.py` | Hiệu ứng minh hoạ nền sáng style 3M: panel thanh đo, vệt đỏ, encode (mũi tên / khiên / viền kính: KHÔNG dùng từ 1.6.11) |
| `scripts/shake.py` | Đo rung, chọn khúc ít rung cho shot chèn (cache `work/shake`); `--stab` chống rung tay khi cần (build không tự dùng) |
| `scripts/bienso/` | Che biển số: `sheet`/`grid`/`fine` (tìm + đọc góc), `tracks.py` (khai báo), `track` (bám phối cảnh), `render` (→ `insert_bs/`, `input_bs/`), `qc` |
| `scripts/capcut_export.py` | Đưa bản dựng vào project CapCut theo track (MC / CHÈN / CHỮ MOV trong suốt / VOICE / NHẠC / SFX) |
| `scripts/stutter.py` | Nghe sâu (lộ lời whisper giấu) + dò lặp / nói lại / vấp / ngừng dài → `cuts.json`; `--check <bản giao>` soát cuối |
| `scripts/data/face_detection_yunet_2023mar.onnx` | Nhận diện mặt (OpenCV YuNet, MIT) cho soát chữ đè đầu/vai |
| `scripts/music.py` | Tự tải bộ nhạc Mixkit có giấy phép + chọn bài theo mood |
| `scripts/gen_image.py` | Tạo ảnh minh hoạ AI trên máy (SDXL + SDXL-Lightning 8 bước, CUDA/MPS): `--install`, `--check`, `<out.png> "<prompt>" --ar --n --look --ref` → PNG + `.json` (prompt/seed) |
| `scripts/qc.py`, `contact_sheet.py` | Soát thông số/LUFS/khoảng lặng, contact sheet |
| `scripts/new_project.py`, `cpu_watch.py` | Tạo khung dự án, canh trần CPU |
| `examples/anim_thuc/` | **Mẫu minh hoạ mặc định**: nền khung thật, nắng khối mềm, phim phủ kính (VF6, 24/11/2026) |
| `examples/f10_10s_16x9_nen_toi.py` | Bản 10 s 16:9 nền tối — mẫu chữ động gọn nhất |
| `examples/mazda_full_16x9.py` + `textfx.py` | Clip 16:9 đầy đủ 20 đoạn: ảnh bảng căn đèn, split so sánh, chip nguồn, end card |

`examples/` là code job thật để học cách dựng (không chạy nguyên xi; đường dẫn từ biến `E365_ROOT` / `PRJ`).
