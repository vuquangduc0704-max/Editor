# Editor
Chỉnh sửa cắt ghép hình ảnh video

## Cài trên máy mới (Windows)

Tải repo (Code → Download ZIP hoặc `git clone`), bấm đúp **`CAI-DAT-EDITOR.bat`**, đợi chữ **XONG**,
rồi mở Claude Code trong thư mục repo: `cd "<thư mục Editor>"; claude`.
Chi tiết: [HUONG-DAN-CAI-DAT.md](HUONG-DAN-CAI-DAT.md).

## OpenMontage

Mở thư mục `Editor-main` trong Codex và gọi `$openmontage-video`. Ví dụ:

> Dùng $openmontage-video để cắt clip trong input thành bản dọc 9:16 và lưu MP4 vào output.

Cắt ghép cơ bản chạy cục bộ bằng FFmpeg và FFprobe. Các quy trình dựng đầy đủ,
motion graphics và tạo media theo nhà cung cấp dùng mã nguồn trong
[`OpenMontage/`](OpenMontage/). Xem [hướng dẫn thiết lập](OpenMontage/README.md#quick-start)
để cài các phụ thuộc cần cho quy trình anh chọn.

Nguồn OpenMontage được nhập từ bản GitHub `2e003e65fa99a0f329478a2c1cdcf26bc481933a`, cập nhật lên `d56b9ab8d55af571f53b13f74257dd8e2929bc74` (11/12/2026: chặn import nguy hiểm trong math_animate, tách props khi render Remotion song song, sửa import hunyuan_video).

## Video giải thích 9:16 (bản đồ số liệu · bản đồ + MC · hoạt hình 3D)

Skill `.claude/skills/video-giai-thich` — gọi `/video-giai-thich` trong Claude Code. Ba kiểu: bản đồ vệ tinh tối + số liệu, bản đồ vùng màu + chỉ số,
hoạt hình 3D Blender. Tự soạn kịch bản có nguồn, giọng AI tiếng Việt miễn phí, chữ khớp từng từ, -14 LUFS. Ví dụ chạy được ở `examples/`.

## Âm thanh giọng MC (trong, rõ, sạch ồn)

Skill `.claude/skills/am-thanh-mc` — gọi `/am-thanh-mc`. Tự đo từng file rồi xử lý: lọc tạp âm AI DeepFilterNet theo mức nền ồn, chặn ù điện,
vá kịch đỉnh/tiếng tách, hạ ồn khoảng nghỉ mềm, EQ thích nghi cho giọng rõ chữ, khử xì, nén 2 tầng, chuẩn độ to; soát ĐẠT/CẦN NGHE LẠI
kèm ảnh phổ trước/sau và file nghe A/B. Gắn vào bản dựng clip bằng 2 dòng trong `build.py` của dự án (xem SKILL.md).

## Kịch bản chữ → phim ngắn tâm lý 9:16

Skill `.claude/skills/drama-editor` — gọi `/drama-editor <kịch bản hoặc file .txt/.md/.docx>`. Không cần footage, diễn viên, voice hay nhạc. Mặc định là Motion Storytelling:
nhân vật vẽ bằng code có biểu cảm, động tác, nhép miệng; nhịp + nhạc đi theo cảm xúc; giọng Việt, phụ đề, soát chất lượng; duyệt xong đưa thẳng vào CapCut tách lớp.
Máy mới: `python .claude/skills/drama-editor/scripts/drama.py setup`. Chế độ `--mode film` (ảnh + video AI trên GPU 8 GB, ~33 GB model) là tuỳ chọn.

## Tuyển cảnh theo lời thoại

Skill `.claude/skills/chon-source` — gọi `/chon-source`. Tìm 2–3 đoạn cho mỗi ý thoại, xem ảnh từng đoạn đúng khung đích, chấm điểm, loại cảnh sai nội dung và cảnh lặp.
`CLAUDE.md` ở gốc repo nhắc Claude tự áp dụng skill này và `/color-grading` khi dựng clip.

## Bộ 3D · motion · VFX · học video mẫu (22/12/2026)

| Lệnh | Việc |
|---|---|
| `/3d-product` | sản phẩm xoay 360° lặp liền, quảng cáo sản phẩm (file 3D hoặc ảnh) |
| `/3d-exploded` | tách rời linh kiện (cùng lúc hoặc tuần tự, bay vào chip), nhãn tiếng Việt |
| `/3d-cinematic` | 9 cú máy điện ảnh, mối cắt bám phách nhạc |
| `/3d-explain` | mô phỏng nguyên lý: tia sáng cốt/pha, tản nhiệt |
| `/motion-graphics` | số đếm, biểu đồ, so sánh, danh sách bước, thẻ thông số, logo, chuyển cảnh |
| `/motion-text` | 12 kiểu animation chữ, đúng dấu tiếng Việt |
| `/vfx-auto` | tia điện, khói, hạt, tia lửa, vòng xung, chùm đèn |
| `/reference-learning` | phân tích video mẫu → công thức dựng, so nháp với mẫu, áp vào nhạc mới |

Lớp 2D xuất MOV ProRes 4444 trong suốt cho CapCut. Bộ máy chung ở `.claude/skills/_xuong`; phần 3D cần Blender 4.5 LTS (bộ cài tự tải).

## Bộ màu (25/12/2026)

| Lệnh | Việc |
|---|---|
| `/color-correction` | cân bằng trắng, phơi sáng, gỡ ám màu, khử tím trên xe đen/kính, cứu vùng trắng 100–109 % |
| `/color-grading` | chọn màu riêng từng cảnh, mặc định giữ tự nhiên; 11 look chỉ dùng khi hợp; `tung_canh.py` chỉnh cả danh sách cảnh |
| `/color-match` | đồng bộ màu nhiều cảnh, nhiều máy quay |
| `/color-reference` | học màu từ video/ảnh mẫu thành look dùng lại |
| `/skin-tone` | màu da MC tự nhiên, bám theo mặt |
| `/color-mask` | chỉnh riêng vùng, vùng tự bám chuyển động, xuất lớp trong suốt |
| `/lut-creator` | tạo, gộp, suy, soát LUT `.cube` |
| `/log-convert` | 12 đường cong Log + HLG → Rec.709, tự nhận profile |
| `/color-qc` | soát màu bản dựng theo mốc giờ |

Bộ máy chung ở `.claude/skills/_mau` (numpy, opencv-python, Pillow, ffmpeg có zscale + lut3d).
