# Motion Storytelling: cách đạo diễn

1. `drama.py run "<kịch bản>" --episode 1 --id <ten> --until voice`
2. Sửa `script/structured_script.json`: `emotion`, `beat` (một câu `climax`), `keywords` (cụm tô vàng). KHÔNG sửa `text`.
3. Viết `input/motion.json` (mẫu đầy đủ: cuối file này). Mỗi câu thoại 1–3 cảnh; câu bỏ trống thì máy dùng cảnh nói cơ bản và báo tên câu.
4. `drama.py resume <id> --until images` → **xem** `storyboard/sheet.jpg` (3 khung mỗi cảnh). Sửa tới khi đẹp.
5. `drama.py resume <id>` → xem `qc/contact.jpg` và vài khung lớn có phụ đề, rồi `drama.py review …`. Đổi cảnh nào chỉ vẽ lại cảnh đó.

## Luật kể chuyện
- Hình nói điều lời KHÔNG nói hết: "sợ làm phiền" = gõ tin rồi xoá; "chờ" = ba chấm mãi không thành lời; "vui vẻ với mọi người" = bữa tiệc rực rỡ trên đầu người ngồi một mình. Không minh hoạ từng chữ một cách máy móc.
- Không quá 2 cảnh `talk` liền nhau. Xen mặt người → đồ vật → ẩn dụ. Cảnh 2–4 s; câu đắt nhất được giữ lâu nhất.
- Màu đi theo cảm xúc: `cold` / `night` mâu thuẫn → `dark` cao trào → `warm` hoà giải. Không ấm sớm.
- Hình gài ở đầu phải được trả ở cuối (khung chat không ai trả lời → cùng khung chat đó có tin "đang bận, tối nói chuyện").
- **Vẽ được thì vẽ, không viết chữ** (anh góp ý 16/12/2026): phụ đề là chữ duy nhất chạy suốt phim. Không nhãn, không chữ động lặp lại phụ đề; dùng biểu tượng, đồ vật, ánh sáng. Chữ khác chỉ còn tin nhắn trên màn hình và thẻ kết.
- Chữ trong tin nhắn là minh hoạ do đạo diễn đặt: giữ ngắn, đúng ý lời thoại, báo người dùng biết.
- Vùng chừa: phụ đề nằm y 1430–1590; nội dung chính ở y 150–1400.

## Nhịp cảm xúc (bắt buộc, làm TRƯỚC khi chọn cảnh)
Viết một dòng `_nhip` ở đầu `motion.json`: từng khúc căng hay chùng, đỉnh ở câu nào. Rồi đặt bốn lớp cùng đi theo nó:
1. **Khoảng lặng** `pace: {id: {before, after, lead, dur}}` (giây; `before` thay quãng nghỉ tự động, `lead` = hình tới trước tiếng, `dur` cho hành động). Cãi: 0.05–0.15 s, câu chồng câu. Sau câu nặng nhất của trận cãi: 2.5–3 s không ai nói. Sau cao trào: 2.5–3 s giữ hình.
2. **Cách đọc** `voice: {id: {tempo, pauses: [["cụm đứng sau quãng lặng", giây]]}}`. Cãi 1.1; nghẹn 0.87 và ngắt 0.5–1 s giữa các ý. Chỉ chèn lặng, không đổi chữ.
3. **Nhạc** `score: [{style, from, to, under, rest, swell, fin, fout}]` (`from`/`to`/`swell` = `D006.end+0.7`, `END`, `START`). Mỗi hồi một bài; nhạc **tắt hẳn** trước cao trào, chỉ còn tim đập, mưa; dâng lại đúng lúc hành động hoà giải (`swell`).
4. **Độ dài cảnh**: ngắn dần khi căng (3.4 → 2.5 → 1.6 s), dài nhất ở cao trào (7–8 s một cảnh liền).
Lỗi bản 1: mọi câu nghỉ đều 0.2–0.3 s, nhạc một mức → không có cao trào. Đo lại đường âm thanh từng giây trước khi giao.

Mức anh duyệt 16/12/2026: 11 câu thoại ≈ 70 s. Nghỉ giữa trận cãi 0.05–0.2 s; sau câu nặng nhất ~2 s; sau cao trào ~1.9 s; `tempo` cãi 1.12–1.18, buồn 0.97–1.0, hoà giải 1.04. Bản 92 s bị chê "hơi chậm".

## Giọng: rõ, khô, không rè
- Tốc độ/cao độ do máy đọc tự tạo (`voice.native`), KHÔNG kéo giãn bằng rubberband, KHÔNG loudnorm động: hai thứ đó làm giọng vang và rè.
- Khoảng lặng thừa trong câu tự rút còn 0,16 s; nghỉ diễn xuất đặt bằng `pauses`.
- Nền phòng thật khẽ, hiệu ứng lùi 9 dB khi có lời, nhạc thấp hơn giọng 19–20 LU. Bộ chặn đỉnh không được ghì quá 3 dB trên lời: đo lại trước khi giao.

## Động tác đúng bối cảnh (soi từng khung lớn trước khi dựng)
- Người phải có tay và tay phải đang làm đúng việc câu nói kể. Chạy thì chân chạy, không trượt dáng ngồi. Giận nhau thì khoanh tay quay lưng; nói với nhau thì mặt hướng vào nhau.
- Ôm = cảnh `hug` (tựa đầu vào vai, tay vòng sau lưng, nhắm mắt), không dùng `two` + hug.
- Bàn tay phải chạm tới vật hoặc người: không lơ lửng, không thò ra ngoài lưng.
- Cảnh `talk` thêm `gest` + `gest_at`: phone, open (xoè tay), point (chìa tay), chest (tay lên ngực), wipe (lau nước mắt). Cả dáng: `figure(pose=…)` lap phone cross self; `dang.stand(walk=1)` chạy, pose umbrella.
- `figure`: yaw/gaze dương = nhìn về phía TRƯỚC MẶT mình.

## Hiệu ứng phủ `fx: [{k, at, dur, amp}]`
shake (câu gắt) · punch (cắt đổi người) · beat (nhịp tim) · tilt · drain (rút màu, `to`) · flash · dark · close (bóng tối khép quanh người, x y r) · rain · anger (nét rối) · lines (vạch dồn) · petals · rays. Mỗi cảnh 1–2 cái, chỉ khi cảm xúc cần; cảnh đau thì đứng yên.

## Mốc thời gian
Số = giây từ đầu cảnh (âm = đã có sẵn). `"@từ trưa"` = lúc giọng đọc tới cụm đó, `"@từ trưa-0.2"`, `"@end"`. Chữ phải khớp lời thoại.

## Cảnh (`kind`) và tham số (`p`)
- `talk`: who, mood → mood2 + turn, tone, size (1.35 trung, 1.85 cận), over (vai người kia), tear + tear_at, shrug, down (cúi mặt), phone
- `hug`: bước lại gần rồi ôm (at, dur) · `two`: gap → gap2 + move_at (1 xa, 0 sát), hug, tone → tone2 + warm_at, mood_a / mood_b, mood2_a / mood2_b, phones
- `chat`: who, with, msgs [{from, text, at, time, heart, color}], clock ("21:40" hoặc ["12:05","21:40",từ,đến]), big_clock, sky [1 trưa → 0 tối], draft [chữ, gõ từ, gõ xong, xoá từ, xoá xong], ring_at (viền story), typing_at / typing_end
- `story`: who xem, star đăng, ago, chat + open (bung từ ảnh đại diện trong chat)
- `portal`: who một mình, star vui ở khung lớn phía trên
- `put_down`: who đặt máy xuống, at; star hoặc chat là thứ đang hiện trên máy
- `wait`: who chờ một mình; thêm comes + comes_at = người kia tới ngồi cạnh, trời ấm lên
- `dayring`: items [[chữ, phần 0–1, màu, giây]], gap_label + gap_at · `papers`: title, items [[chữ, giây tích]]
- `strike`: như talk + word, word_at, strike_at · `threads`: hai người quay vào nhau, dây thành tim · `card` (END): hi, choices
- Kể không chữ (`canh_dien.py`): `clockwait` (đợi cơm, trưa → đêm; spin, reply) · `spotlight` (bị hỏi cung; eyes) · `rift` (nứt đôi; open) · `teardrop` (nước mắt rơi lên story; hit) · `flood` (tin nhắn vây quanh rồi rơi rụng; calm) · `longwait` (ngày đêm trôi, chờ dưới mưa; cycles, stop, rain_at) · `umbrella` (chạy tới che ô, trời ấm; comes, at, stop) · `memory` (vỡ lẽ, ký ức hiện quanh đầu; panels)
- Đời sống (`canh_doi.py`, tập 2–5), đều không chữ:
  · Tiền bạc: `table2` (ngồi đối diện qua bàn; place restaurant|cafe|street, food fine|coffee|noodle, a/b có thể là bạn bè, bill [[giây, −1..1, độ dài]], card, away_a/b, eat, hold, laugh) · `wallet` (tiền bay khỏi ví; out, n) · `burden` (khối đè lên tay; items [[icon, giây]]) · `shrink` (hết tiền, thấy mình bé lại; other, at) · `noodle` (ăn mì gói cuối tháng; days, n, ping) · `hands` (tay đặt lên tay; item phone = đưa máy)
  · Riêng tư: `whisper` (cả nhóm biết) · `leak` (chụp tin gửi nhóm; shot; back 1 = thu hồi) · `halfstory` (ảnh xé đôi, kể một phía; hide, cut, back 1 = ghép lại) · `accuse` (bị chỉ trỏ ngoài đường) · `monster` (con quỷ trong mắt người khác; at) · `keep` (dây thành tim + khoá; lock)
  · Ranh giới: `bed` (11 giờ đêm, một người cầm máy; phone, pings, col) · `album` (ảnh cũ; items [{a, b, at, near}]) · `line` (vạch giữa tình bạn và tình yêu; me love friend at; mode draw = vẽ lại) · `walk` (nắm tay đi dạo)
  · Lắng nghe: `rewind` (tua ngược) · `scold` (sếp la) · `pointed` (mọi ngón tay chĩa vào; at, calm) · `graded` (bị giơ bảng X hai lần; other, a, b) · `alone` · `sitdown` (bước tới ngồi cạnh; comes, at, touch, nod, warm) · `choice` (lắng nghe hay giải pháp; a, b)
  · `thought` (người ở dưới, khung lớn chiếu một cảnh khác; panel {kind, p, at, t}) dùng cho điều đang nghĩ, so sánh, đảo vai.
  · Vai phụ dùng ngay: ban_nu ban_nu2 ban_nam ban_nam2 nu_khac nam_khac sep.
- Tập 6–10 (`canh_song.py`), đều không chữ:
  · Đòi chia tay: `pull` (níu tay giữ lại; at 3 mốc = 3 khung, 1 mốc = toàn khung; slip = tay tuột) · `mendheart` (tim nứt rồi khâu lại, lần sau nứt tiếp; hits) · `muted` (muốn nói rồi nuốt vào; tries) · `leavedoor` (cửa khép lại, cao trào; go, shut [đầu, cuối])
  · Việc nhà: `gaming` (giỏ đồ rơi, anh chơi game; at, pause) · `gamepad` (pause | off) · `chore` (item dishes|trash, reveal = cô đứng sau nhắc, t0 nối cảnh) · `mindload` (việc phải nhớ quay quanh đầu; items, heavy, stop) · `shift` (cùng đi làm, về nhà một người vẫn làm; rest, work) · `mess` (phòng bừa; clean 1 = gọn, who + at = về tới cửa, him) · `handover` (việc bay sang phía anh; 3 items) · `homejob` (item fridge|washer)
  · Đùa quá trớn: `banquet` (bàn tiệc; laugh [đầu, cuối], prize + crack = điều tin cậy bị đem ra cười, focus, tease + stop = cô đưa tay ngăn) · `carout` · `carin` (trong xe; away_a/b, touch, still, warm) · `secret` (trao điều thầm kín; own 1 + crack) · `mask` (mặt nạ cười hạ xuống; drop)
  · Mật khẩu: `tablephone` (mode grab|lay|pick|putdown|push) · `privacy` (ba ngăn có khoá) · `surveil` (camera, kính lúp; items) · `trust` (bấm thì sáng, nhả thì tắt; press [[bấm, nhả]])
  · Ước mơ: `promo` · `climb` (leo bậc tới ngôi sao) · `balloons` (bóng ước mơ bay mất; items, reveal = bóng người kia còn nguyên) · `daybreak` (sang hôm sau) · `lift` (thang máy; out 1 = nền thẻ kết)
  · Icon thêm: shirt water bolt cart calendar plane camera pin call star dish trash.
- `talk` nhận `wear` (đổi trang phục) và `place` car | lift. `choice` nhận `syms`, `mood`, `tone`. Cấp phim: `"weather": "rain"` (mưa ngoài cửa sổ), `"places": {"S02": "car"}` (tiếng nền theo từng phân cảnh).
- Cảnh đầu của câu: `at` của riêng cảnh phải nằm trong `p`; `at` ngoài `p` là giây cắt sang cảnh đó.
- Thẻ kết đổi nền: `END: [{p: {scene: {kind, t, p}}}]` (mặc định là cảnh ôm).
- `dayring` nhận `icon:work|beer|game|heart` thay chữ; `gap_who` = chân dung bị ép mỏng, `gap_keep` = được giữ chỗ
- Tâm trạng: normal happy confused frustrated angry disappointed sad regretful calm silent. Tone: night cold dark warm day.
- Chuyển cảnh `tr`: cut snap fade slow slide up iris zoom. Tiếng `sfx` `[tên, giây, độ dài]`: pop ting whoosh thud paper tick clock key crowd cup phone door rain heart riser drone boom crack drop breath steps shimmer.
- Kịch bản cần ẩn dụ chưa có (hoá đơn, ví tiền, mì gói…): viết thêm hàm cảnh vào `scripts/canh.py`, thêm vào `KINDS` và danh sách này.

## Lỗi đã gặp
- Phụ đề trắng chìm vào áo kem, đè ô nhắn tin → nền bo tròn, hạ thấp, ngắt ở dấu phẩy. Tay cầm máy che tin nhắn → ngón tay chỉ chạm mép máy.
- Đồ vật phải có tay cầm (ly bia lơ lửng); nhãn không đè mặt; phủ xanh/tối lên da quá 20 % là mặt xám.
- Mốc `"@cụm"` khớp LẦN ĐẦU cụm đó xuất hiện, không phân biệt hoa thường: "@Em muốn" trúng "Điều em muốn" → ghi dài thêm ("@Em muốn biết").
- Cảnh sau phải nối tông màu cảnh trước: ôm sau một cảnh ấm thì `hug` thêm `tone: warm`.
- Xuống dòng xé đôi từ ghép ("thời / gian", "chia / tay") → `ngat_chu.py` lo cho phụ đề, thẻ kết, tin nhắn; gặp từ mới bị xé thì thêm vào `GHEP`.
- Người trong khung hồi tưởng nhép miệng theo lời đang kể → `thought` tự khép miệng, `banquet` dùng `mute: 1`.
- Vật bay quanh người không được lướt qua mặt: nửa dưới vòng quay phải đi sau lưng.
- Chữ trắng/kem, trang phục: cảnh cầm máy (`chat`, `held`) phải nhận cùng `wear` + `place` với cảnh trước và sau.
- Xem bảng duyệt chưa đủ: phụ đề chỉ có ở bản dựng, phải soi lại `qc/contact.jpg`.

## Mẫu đầy đủ
`samples/motion_tap02.json` … `motion_tap10.json` (tiền bạc, riêng tư, ranh giới, lắng nghe, đòi chia tay, việc nhà, đùa quá trớn, mật khẩu, thăng chức) và `samples/motion_tap01.json` (tập "Có thời gian đăng story…", bản 3: 25 cảnh, 71 s, có nhịp + nhạc theo hồi + cử chỉ tay).
