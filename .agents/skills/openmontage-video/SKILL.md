---
name: openmontage-video
description: Dựng video từ đường dẫn thư mục, liên kết thư mục hoặc file nguồn do người dùng cung cấp. Đọc brief, kịch bản, footage, âm thanh và hình ảnh trước khi cắt ghép, hoàn thiện và xuất MP4. Dùng cho yêu cầu dựng clip bằng OpenMontage, video review ô tô và footage gara, bao gồm video dọc và ngang.
---

# Dựng video từ thư mục nguồn

Xác định thư mục gốc Editor từ vị trí skill (`../../..`). Giữ các đường dẫn nguồn dạng tuyệt đối khi chạy lệnh từ thư mục khác. Với lệnh OpenMontage, dùng thư mục `OpenMontage/` trong Editor làm thư mục làm việc. Lưu bản dựng và tệp trung gian vào một thư mục riêng cho mỗi lượt trong `output/` của Editor hoặc đường dẫn xuất người dùng chọn. Giữ nguyên các tệp nguồn.

## 1. Mở đường dẫn và kiểm kê tư liệu

- Nhận đường dẫn Windows, UNC, URI `file://`, liên kết thư mục đã được chia sẻ, hoặc đường dẫn một file. Nếu người dùng không chỉ định nguồn, kiểm tra `input/` của Editor. Với liên kết từ xa, dùng quyền truy cập sẵn có để mở đúng thư mục và đưa các tệp cần dựng về máy. Nếu nguồn chính bị khóa quyền, chưa tải xuống hoặc mất kết nối, nêu chính xác thư mục hoặc file cần cấp lại quyền hay cung cấp bản cục bộ.
- Duyệt thư mục con trong phạm vi được cung cấp. Xác định brief, kịch bản, shot list, thứ tự cảnh, transcript hoặc SRT, video, voice-over, nhạc, SFX, ảnh, logo và tư liệu tham chiếu. Bỏ qua file ẩn, cache, proxy, bản render cũ và thư mục đầu ra, trừ khi brief chỉ định dùng. Nếu nguồn là một file, đọc file đó và các tài liệu đi kèm do người dùng chỉ định.
- Đọc nội dung tài liệu trước khi lập timeline. Dùng FFprobe xác nhận thời lượng, tỷ lệ khung, hướng xoay và track âm thanh. Nghe đoạn thoại hoặc đọc transcript có timecode. Trích khung hình để kiểm tra cảnh, mặt MC, thân xe, chi tiết kỹ thuật và hình minh họa. Ghi nhanh nguồn nào sẽ dùng, vai trò, thứ tự và yêu cầu xuất. Ưu tiên chỉ định của người dùng, sau đó brief hoặc shot list, rồi mới tới thứ tự tên tự nhiên khi tên file thể hiện thứ tự quay.

## 2. Cắt ghép và phối hợp hình tiếng

- Lập timeline theo brief. Với review ô tô hoặc footage gara, giữ đủ câu hook, nội dung chính, cảnh minh họa thao tác và kết đoạn theo mục tiêu của clip. Ưu tiên câu thoại trọn ý và chuyển cảnh hợp lý. Rà khoảng lặng bằng hình hoặc tiếng trước khi cắt vì đoạn đó có thể là B-roll hữu ích. Cắt bỏ đoạn lỗi hay lặp đã xác định.
- Với video đơn giản từ một file hoặc các clip cùng thư mục theo thứ tự tên, đọc `.claude/skills/rough-cut/SKILL.md` và dùng `.claude/skills/rough-cut/rough_cut.py` nếu có. Thực hiện theo thứ tự `analyze` → ghi đoạn giữ và crop → `validate` → `render`. Script nhận video ở ngay thư mục chỉ định và giữ thứ tự phân tích, nên dùng FFmpeg hoặc pipeline phù hợp khi nguồn nằm rải nhiều thư mục, cần đổi thứ tự hoặc thêm lớp hình tiếng. Với thao tác FFmpeg, đọc `OpenMontage/.agents/skills/video-edit/SKILL.md`.
- Căn B-roll, ảnh, logo, phụ đề và hiệu ứng vào timecode của timeline đã cắt. Dùng ảnh tĩnh có thời lượng phù hợp với lời thoại. Đồng bộ âm thanh rời theo mốc rõ ràng hoặc âm thanh gốc. Giữ giọng nói rõ, hạ nhạc dưới lời và rà chỗ chuyển cảnh để tránh hụt tiếng hoặc clipping. Dùng màu chữ, font và hiệu ứng theo brief. Soát dấu tiếng Việt và vị trí chữ trên khung hình.
- Với sản xuất nhiều giai đoạn, đọc `OpenMontage/AGENT_GUIDE.md` và `OpenMontage/PROJECT_CONTEXT.md`. Dùng kết quả kiểm kê cho bước `source_media_review`. Chọn pipeline và công cụ theo yêu cầu, chẳng hạn `talking-head` cho footage MC, `clip-factory` cho nhiều clip từ một bản dài hoặc `hybrid` cho footage kết hợp đồ họa. Xác định nhà cung cấp, quyền truy cập và chi phí trước khi gửi media lên dịch vụ bên ngoài hoặc chạy tác vụ tính phí.

## 3. Xuất và kiểm tra bản hoàn chỉnh

- Tiếp tục từ kiểm kê tới bản xuất trong cùng lượt khi đã có đủ nguồn và công cụ. Tạm dừng nếu người dùng yêu cầu duyệt tay hoặc một trở ngại thực sự làm thay đổi đầu ra.
- Theo tỷ lệ, độ phân giải, định dạng và thông số người dùng yêu cầu. Với video ngắn đăng mạng xã hội khi brief chưa ghi tỷ lệ, dùng 9:16 ở 1080 × 1920. Với bản ngang 16:9, dùng 1920 × 1080. Mặc định xuất MP4 H.264 với AAC khi có âm thanh.
- Kiểm tra bản xuất bằng FFprobe và xem khung hình tại hook, điểm cắt, đoạn có chữ và cảnh cuối. Rà thời lượng, tỷ lệ, crop chủ thể, dấu tiếng Việt, độ rõ của lời thoại và đồng bộ hình tiếng. Sửa lỗi và kiểm tra lại trước khi bàn giao. Trả đường dẫn MP4 thực tế, kèm bản cắt hoặc phụ đề nếu đã tạo và người dùng cần.

## 4. Học từ OpenMontage (11/12/2026)

Bổ sung, không thay các mục trên. Chi tiết, thông số và lệnh FFmpeg đã chạy thử: `references/hoc-openmontage.md`. Chỗ vênh với luật xưởng (không grain, không mũi tên/tracking 3D/glow, hình thật đúng xe, nháp → duyệt → CapCut) thì luật xưởng thắng, xem mục 14 của file đó.

- **Kiểm kê có số đo:** probe (VFR, xoay), ảnh tóm tắt `tile`, độ sáng `signalstats`, độ nhoè `blurdetect`, dò cảnh cắt `scdet`; ghi bảng log máy quay, vai trò và rủi ro trước khi lập timeline.
- **Phân tích clip mẫu theo 5 khía cạnh:** chủ thể, chuyển động, bối cảnh (lớp chữ ghi riêng), khung hình và máy quay; đo ASL và số cắt/phút; học kiểu mới thì làm mẫu 10–15 s trước, không sao chép mẫu.
- **Bảng lời → hình:** lập theo từng câu MC; chấm mỗi hình 1–5 và chỉ dùng từ 3; sai góc nhìn thì tìm shot khác; thiếu hình đúng thì để trống và báo.
- **Cắt lời MC:** bỏ lặng >1,5 s, giữ nghỉ thở 0,3–0,8 s, đệm 0,08 s, cắt đúng ranh giới từ; dùng từ điển sửa ASR cho tên sản phẩm.
- **J/L-cut và chuyển cảnh:** dùng ≤4 kiểu chuyển cảnh, phần lớn cắt thẳng; dùng J/L-cut 0,3–0,5 s ở điểm nối khó; fade tiếng 5–10 ms ở mọi điểm cắt.
- **Nhịp và beat:** đổi độ dài shot có chủ đích, không để 3 shot liền cùng độ dài; cắt quan trọng trên phách; chỉ ngắt nhạc một lần trước khoảnh khắc đẹp nhất; không freeze frame cuối; speed ramp không được che thao tác.
- **Màu:** khớp các máy trước (so YAVG/UAVG/VAVG) rồi phủ một tông chung; thứ tự bộ lọc từ cân trắng tới LUT 60–80 %; thử trên 1 khung trước; màu sơn xe và độ tối phim là bất biến.
- **Quảng cáo sản phẩm:** tách bất biến (xe, mã phim, logo) khỏi biến số sáng tạo; vai trò shot gồm hero ¾, insert, thao tác, khoảnh khắc và packshot; khung 15/30/60 s; hook ở khung 1, chữ hiện trong 0,5 s.
- **Clip-factory:** lấy transcript làm gốc, chấm 5 tiêu chí, áp phép thử đứng một mình; đa dạng loại clip (thi công, trước/sau, thông số, cảm nhận, giá/bảo hành); mỗi clip render và soát riêng.
- **Duyệt và soát:** cổng cứng là nháp → duyệt → CapCut; tự soát theo mức độ, tối đa 2 vòng, mỗi lỗi kèm cách sửa; kiểm `blackdetect`, `freezedetect`, `ebur128` (-14 LUFS, ≤ -1 dBTP), ảnh vùng an toàn và ≥4 khung; đi hết checklist cuối file trước khi giao.

## 5. Công cụ AI tạo/xử lý media (học từ OpenMontage, 11/12/2026)

- Trước khi tạo/xử lý media bằng AI (tách nền, phóng nét, ảnh/video/nhạc AI, lip-sync), đọc `references/cong-cu-ai-openmontage.md` để chọn công cụ chạy trên máy, hợp GPU 8 GB.
- Ưu tiên công cụ cục bộ miễn phí (`bg_remove`, `upscale`, `face_restore`, `local_diffusion`, `wan_video` 1.3B, `audio_enhance`, `music_library`); công cụ cần API key/trả phí → báo tên dịch vụ + chi phí ước tính, được anh đồng ý mới chạy.
- Ảnh/video AI chỉ minh hoạ khái niệm, không làm bằng chứng thông số hay trước/sau; không vẽ chữ, logo, biển số trong prompt (chèn bằng lớp riêng); cần đúng đời xe → dùng footage/ảnh thật.
- Tách nền, phóng nét, phục hồi mặt là bước chuẩn bị tư liệu trước khi dựng; ảnh AI phải phóng nét + chỉnh màu cho đồng với footage.
- Prompt video theo 5 ô (chủ thể, chuyển động, bối cảnh, không gian, máy quay); ưu tiên image-to-video từ khung hình thật; mỗi đoạn ≤ 5 s làm cảnh chèn.
- Giọng MC: dùng skill `am-thanh-mc` (chính); `audio_enhance` của OpenMontage chỉ là phương án dự phòng.
