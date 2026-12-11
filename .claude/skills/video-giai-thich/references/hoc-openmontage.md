# Học từ OpenMontage (11/12/2026)

Rút từ thư viện `OpenMontage/skills/` trong repo (chỉ đọc, không sửa). Chỉ ghi những gì **chưa có** trong `SKILL.md` và `references/` của skill này, và chỉ ghi cái dùng được cho clip giải thích dọc 9:16 tiếng Việt.
Thông số gốc tính cho khung 1080p, ở đây đã đổi sang khung 1080×1920 và tiếng Việt.

**Luật ưu tiên:** chỗ nào OpenMontage vênh với luật đang có (SKILL.md, các file mẫu, góp ý của anh) thì **luật đang có thắng**. Những chỗ vênh được ghi rõ bằng dòng *Vênh:*.

Viết tắt nguồn: `OM/` = `OpenMontage/skills/`.

---

## 1. Kịch bản và hook

### 1.1 Hook trong 3 giây đầu
- **Kỹ thuật.** Ngay khung đầu tiên phải có chuyển động. Chữ hook hiện trong **0,5 s đầu**, giọng vào **ngay từ 0 s**. Không mở bằng logo, không màn đen, không câu chào.
- **Vì sao.** Hơn 70 % người xem TikTok quyết định lướt hay xem trong 3 s, trung bình ở giây **1,7**. Nhiều người xem tắt tiếng nên đọc chữ trước khi nghe.
  Tỉ lệ còn xem ở giây 3 từ 70 % trở lên thì clip được phân phối tốt. Mốc cần giữ: 3 s ≥ 70 %, 15 s ≥ 60 %, 30 s ≥ 50 %.
- **Áp vào bộ máy.**
  - `TieuDe` / `TieuDeSerif` / `TieuDeHaiTang` đặt hiện từ `t = 0`, thời gian vào tối đa **0,3 s**.
  - `Cam.tron` phải đang bay ngay từ khung 0, không đứng yên chờ.
  - Mở bằng `may_bay_vao` thì chữ hook vẫn hiện trên lớp mây, không đợi mây tan.
  - Không đặt khoảng lặng đầu file `giong.wav`. Cắt phần im lặng trước từ đầu tiên trong `moc.json` xuống **≤ 0,1 s**.
- **Nguồn.** `OM/creative/short-form.md` (The 1-Second Hook, Hook Rules).

### 1.2 Sáu mẫu câu hook
- **Kỹ thuật.** Chọn 1 trong 6 mẫu:
  - **số bất ngờ:** "[con số trái trực giác]. Đây là lý do.";
  - **lật ngộ nhận:** "Ai cũng nghĩ X. Thật ra là Y.";
  - **thời sự:** "[Sự kiện] vừa đổi mọi thứ về [chủ đề].";
  - **câu hỏi đời thường:** "Sao sáng nào cũng kẹt?";
  - **tương phản:** "A mất 40 phút, B mất 12 phút.";
  - **chuyện trong nghề:** "Điều về X mà không ai nói."
- **Luật cho hook.**
  - Hook dài **≤ 25 chữ** (bản gốc là 20 từ tiếng Anh).
  - Hook phải mở ra một khoảng trống thông tin, tức người xem phải xem tiếp mới biết câu trả lời.
  - Hook phải dựa trên **một số liệu hoặc sự kiện có nguồn**.
  - Cấm mở bằng "Trong video này…", "Xin chào các bạn…", "Hôm nay mình sẽ…".
- **Cách viết.** Viết hook bằng lời của mình trước, rồi mới so với mẫu để gọt. Xuất phát từ mẫu thì clip nào cũng na ná nhau.
- **Áp vào bộ máy.**
  - Câu 1 trong `kich_ban.json` là hook.
  - Kiểu H giữ "móc nghịch lý 3 sự việc" (*vênh nhẹ:* mẫu H dài 0–17 s; luật H thắng, nhưng câu **đầu tiên** của phần móc vẫn phải tự đứng được như một hook ≤ 25 chữ).
- **Nguồn.** `OM/pipelines/explainer/proposal-director.md` (3a Title and Hook, 3e), `OM/creative/storytelling.md` (Hook Types).

### 1.3 Ngộ nhận trước, sự thật sau
- **Kỹ thuật.** Nêu điều người xem đang tin trước, rồi mới lật lại. Ví dụ: "đi sớm 10 phút là hết kẹt" → "nhưng kẹt cũng sớm theo".
- **Vì sao.** Nghiên cứu của Derek Muller (ĐH Sydney, 2008): video nêu ngộ nhận rồi bác bỏ giúp người xem hiểu và nhớ tốt hơn hẳn video chỉ nói điều đúng.
- **Áp vào bộ máy.** Hợp với kiểu E (lời đồn "đường băng"), kiểu giao thông (màn chia đôi HÔM QUA | HÔM NAY) và kiểu H (nghịch lý).
  Hình của câu ngộ nhận có thể **gạch** bằng `gach_ten_cu` hoặc **đóng dấu** bằng `ConDau` khi lật lại. Không dùng mũi tên.
- **Nguồn.** `OM/creative/storytelling.md` (Misconception-First Approach).

### 1.4 Nối ý bằng "nhưng / vì vậy", không bằng "và rồi"
- **Kỹ thuật.** Giữa hai ý liền nhau phải có quan hệ nhân quả hoặc đảo chiều:
  "Đây là điều bạn nghĩ → **nhưng** → **vì vậy** cần hiểu Y → **nhưng** Y lại sinh câu đố mới → **vì vậy** đáp án là Z."
- **Vì sao.** "Và rồi" làm clip thành một danh sách, người xem không thấy lý do để xem tiếp.
- **Áp vào bộ máy.** Soát kịch bản: không có hai câu liền nhau chỉ nối bằng "và", "rồi", "tiếp theo". Mỗi chương (kicker kiểu H) mở bằng một "nhưng" hoặc một câu hỏi.
- **Nguồn.** `OM/creative/storytelling.md` (The "But-Therefore" Method), `OM/pipelines/explainer/script-director.md` (Step 3).

### 1.5 Khung truyện theo độ dài
- **Kỹ thuật.** Hook → căng thẳng / khoảng trống thông tin → các khái niệm xếp từ dễ đến khó → khoảnh khắc "à ra thế" → ví dụ chứng minh → "vậy thì sao" → chốt, gọi lại hook.

  | Dài | Số khái niệm | Hook | Căng | Lõi | Ví dụ | Chốt |
  |---|---|---|---|---|---|---|
  | 30 s | 1 | 2–3 s | 4–5 s | 15 s | 5 s | 3 s |
  | 60 s | 1–2 | 5 s | 10 s | 30 s | 10 s | 5 s |
  | 2 phút | 2–3 | 8 s | 15 s | 60 s | 25 s | 12 s |
  | 3 phút | 3–5 | 8 s | 22 s | 100 s | 30 s | 15 s |

  Mỗi 30–45 s **tối đa 1 khái niệm mới** (nguyên lý chia đoạn của Mayer).
- **Vì sao.** Khoảng 50 % người xem bỏ đi trong 30 s đầu, nên hook và phần căng thẳng phải xong trước giây 30.
- **Áp vào bộ máy.** Khi lập `kich_ban.json`, gắn nhãn đoạn cho từng câu (`"doan": "hook" | "cang" | "loi" | "vi_du" | "chot"`) để soát tỉ lệ.
  Kiểu H đã có cấu trúc chương riêng; *luật H thắng*, bảng này chỉ để kiểm số khái niệm.
- **Nguồn.** `OM/creative/storytelling.md` (Explainer Arc, Scaling by Duration, Mayer).

### 1.6 Ngân sách chữ theo tốc độ giọng tiếng Việt (đo thật)
- **Kỹ thuật.** Đo trên `moc.json` của 3 clip đã làm (Edge TTS +8 %):
  - "Thủ Đức có gì chơi": 4,30 chữ/s tính cả khoảng nghỉ, 4,71 chữ/s khi đang nói;
  - "Kẹt xe": 4,29 / 4,92;
  - "Một buổi chiều": 3,83 / 4,51.

  Lấy **~4,3 chữ/s** (một chữ = một âm tiết) làm ngân sách:

  | Dài | Số chữ |
  |---|---|
  | 15 s | 55–65 |
  | 30 s | 115–130 |
  | 60 s | 230–260 |
  | 90 s | 340–380 |
  | 2 phút | 460–510 |

- **Luật.**
  - Lời đọc chiếm **85–90 %** thời lượng clip. Phần còn lại để mở và kết "thở".
  - Vượt ngân sách **> 20 %** thì cắt câu, không tăng tốc giọng (tăng tốc nghe gấp).
  - Sau khi `giong.lam_giong`, câu nào dài hơn dự kiến **> 15 %** thì viết lại câu đó hoặc kéo dài cảnh tương ứng.
- **Áp vào bộ máy.** Đếm `len(c["tu"])` trong `moc.json` và so với kế hoạch. *Vênh:* OpenMontage khuyên 180–200 từ/phút cho short-form, nhưng luật đang có (+8 %; kiểu H +0 đến +6 %) **thắng**.
- **Nguồn.** `OM/pipelines/explainer/scene-director.md` (Step 4b), `OM/pipelines/explainer/script-director.md` (Timing Estimation), `OM/pipelines/explainer/executive-producer.md` (After SCRIPT/ASSETS).

### 1.7 Mỗi câu kèm một gợi ý hình và một ý đồ máy quay, tả bằng hình chứ không bằng cảm xúc
- **Kỹ thuật.** Mỗi câu trong kịch bản có thêm 2 trường:
  - `"hinh"`: thấy gì, bật lúc chữ nào;
  - `"may"`: một dòng tả máy quay, ví dụ "bay thấp dọc QL13, nghiêng 0,5, hướng đi chỉ lên trên".
- **Luật viết.**
  - Không viết tính từ cảm xúc như "hoành tráng", "kịch tính". Viết **nguyên nhân hình**, ví dụ "máy kéo lùi từ z17 về z12, ghim đỏ còn lại giữa khung".
  - Câu nào giới thiệu hoặc tắt một chủ thể thì ghi rõ: **hiện ra / biến mất / chuyển sang / luân phiên**.
- **Vì sao.** Tính từ cảm xúc không quy ra được điểm ảnh. Tả cụ thể thì lúc dựng không phải đoán.
- **Áp vào bộ máy.** Hàm `ve_khung` đọc `"hinh"` và `"may"` để đặt mốc `t_tu(câu, chữ)` và tham số `Cam`. Thiếu `"hinh"` thì câu đó dễ thành bản đồ đứng yên.
- **Nguồn.** `OM/creative/storytelling.md` (Anti-Subjective Rule, Subject Transitions, Camera Intent Per Beat), `OM/pipelines/explainer/script-director.md` (Enhancement Cues).

### 1.8 Mốc báo hiệu, nhịp thở, khoảng lặng
- **Kỹ thuật.**
  - **Câu báo hiệu:** mỗi 30–45 s có một câu như "Đây mới là chỗ thú vị", "Nhưng khoan đã".
  - **Nhịp thở:** mỗi 45–60 s chèn một khoảnh khắc nhẹ, ví dụ gag "dự định 1 ly → thực tế cả túi" đã có.
  - **Phá nhịp:** với clip dài hơn 90 s, cứ 45–90 s đổi hẳn kiểu hình một lần.
  - **Sau câu "à ra thế":** để **0,6–1,0 s** không lời, hình chốt đứng giữa khung. Bản gốc ghi 1–3 s, nhưng trên TikTok im lặng lâu thì người xem lướt đi.
- **Vì sao.** Bộ nhớ ngắn hạn cần nhịp để ghi nhận. Khoảng lặng ngắn làm câu chốt nặng ký hơn.
- **Áp vào bộ máy.** Đi cùng luật "ngắt nhạc trước câu chốt" của kiểu giao thông. Khoảng lặng tạo bằng cách chèn im lặng sau câu trong `giong.wav` trước khi gióng mốc.
- **Nguồn.** `OM/creative/storytelling.md` (Pacing Rules, Guided Discovery).

### 1.9 Bỏ chi tiết hay nhưng lạc đề
- **Kỹ thuật.** Chi tiết nào không phục vụ câu hỏi lõi thì cắt, kể cả khi nó thú vị.
- **Vì sao.** Theo nguyên lý mạch lạc của Mayer, "chi tiết quyến rũ" làm người xem hiểu kém đi 20–30 %.
- **Áp vào bộ máy.** Soát từng câu bằng câu hỏi: "bỏ câu này thì câu hỏi lõi còn được trả lời không?" Còn thì bỏ.
- **Nguồn.** `OM/creative/storytelling.md` (Mayer's Principles: Coherence).

---

## 2. Nhịp dựng và chuyển động

### 2.1 Giữ hình sau khi lộ ra
- **Kỹ thuật.**

  | Lúc | Giữ bao lâu |
  |---|---|
  | Thông tin chính trên khung | 1,0–2,0 s |
  | Ngay sau khi lộ ra (số, biểu đồ, con dấu) | 1,5–3,0 s |
  | Giữa hai nhịp chuyển động | 0,3–0,5 s |
  | Chuyển nhanh | 0,1–0,2 s |

- **Vì sao.** Không có khoảng đứng thì người xem không kịp ghi nhận cái vừa hiện.
- **Áp vào bộ máy.** Trong `.ve(fr, t)`, sau khi `u` đạt 1 thì phần tử phải **đứng yên** (chỉ trôi rất nhẹ theo camera) đủ thời gian trên rồi mới thêm phần tử mới.
  *Đi cùng luật đang có:* bản đồ không đứng yên quá 3 s. Phần "giữ" ở đây là giữ **phần tử**, còn nền và camera vẫn trôi nhẹ.
- **Nguồn.** `OM/creative/animation-pipeline.md` (Hold Frames), `OM/pipelines/animation/edit-director.md`.

### 2.2 So le và dàn cảnh
- **Kỹ thuật.**
  - Nhiều phần tử cùng vào thì lệch nhau **3–6 khung (0,1–0,2 s)** và vào từ cùng một hướng.
  - Không quá **3–4 phần tử mới** trong cùng một lúc.
  - Tại mỗi thời điểm chỉ **một thứ chuyển động chính**. Phần tử chính vào trước, phần tử phụ vào sau.
- **Vì sao.** Mọi thứ hiện cùng lúc làm mất mạch kể. Hiện so le thì mắt người xem đi theo đúng thứ tự.
- **Áp vào bộ máy.** `CheckList(nhip=0.6)` và `BieuDoCot` (trễ 0,35 s/cột) đã so le theo lời đọc, *giữ nguyên*.
  Với chip, nhãn hay icon vào theo cụm, dùng độ trễ 0,1–0,2 s. Khi một con số đang đếm lên thì camera chỉ trôi rất chậm.
- **Nguồn.** `OM/creative/animation-pipeline.md` (Staging, Stagger and Choreography), `OM/creative/manim-usage.md` (`lag_ratio` 0,1–0,2).

### 2.3 Đường cong chuyển động
- **Kỹ thuật.**

  | Việc | Đường cong | Trong `lop_chu` |
  |---|---|---|
  | Vào cảnh | easeOutCubic | `ease` (đúng sẵn) |
  | Đổi vị trí, đổi cỡ trong cảnh | easeInOutCubic | `ease_io` (smoothstep, gần đúng) |
  | Ra khỏi cảnh | easeInCubic `u**3` | chưa có hàm riêng, viết `u ** 3` tại chỗ |
  | Bật nảy (chip, ghim, con dấu) | easeOutBack | `back(u, k=1.6)` |

- **Luật.**
  - **Không dùng tuyến tính cho chuyển động.** Tuyến tính chỉ dùng cho độ mờ hoặc màu.
  - Vượt đích **10–15 %** rồi về chỗ trong 3–5 khung. `back` với k = 1,6 vượt khoảng 10 % nên đạt.
  - Có thể lùi ngược **2–3 khung** trước một cú bật quan trọng (anticipation).
  - Một clip nên có **≥ 3 kiểu đường cong** khác nhau.
- **Vì sao.** Tuyến tính trông máy móc. Cùng một đường cong lặp cả clip thì nhàm.
- **Nguồn.** `OM/creative/animation-pipeline.md` (Easing Curves, Timing Principles), `OM/creative/typography.md` (Easing), `OM/meta/bespoke-composition.md` (≥ 3 easing).

### 2.4 Chuyển cảnh mang nghĩa, chỉ 2–3 loại mỗi clip
- **Kỹ thuật.**

  | Loại | Nghĩa | Thời lượng | Trong bộ máy |
  |---|---|---|---|
  | Cắt cứng | cùng chủ đề, đổi góc | 0 | cắt theo câu (kiểu B) |
  | Phóng vào | đi sâu chi tiết | 0,8–1,2 s | `Cam.tron` z thấp → cao, phóng sát (kiểu D) |
  | Thu ra | nhìn toàn cảnh | 0,8–1,2 s | lùi ra trục `DongThoiGian` (H), thu về bản đồ toàn vùng |
  | Nhoè – nét | đổi chương | 0,4–0,6 s | `chuyen_mo` |
  | Biến hình | khái niệm tiến hoá | 1,0–2,0 s | nét mực biến hình (D) |
  | Cắt khớp hình | cùng hình dạng, khác nội dung | 0 | ghim → ảnh thật cùng chỗ |

- **Luật.**
  - Mỗi clip chọn 2–3 loại và giữ đúng nghĩa của từng loại.
  - Cắt cứng là kiểu chuyển kín đáo và chuyên nghiệp nhất.
  - Âm thanh chuyển cảnh vào **trước hình 10–20 ms**.
- **Nguồn.** `OM/creative/animation-pipeline.md` (Scene Transitions, Transition Rules).

### 2.5 Đa dạng cảnh, không dựng cả clip quanh một "nhân vật chính"
- **Kỹ thuật.**
  - Không quá **3 cảnh liền nhau cùng loại**, mỗi clip có **≥ 3 loại cảnh**. Cảnh dày thông tin (biểu đồ, bản đồ nhiều lớp) xen với cảnh "thở" (một con số to, một ảnh thật).
  - Mỗi cảnh có **chủ thể chính khác cảnh trước**.
  - "Thiết bị đặc trưng" của clip (nét mực biến hình, chồng xu, con dấu) chỉ xuất hiện ở **1–2 nhịp đỉnh**. Thử bỏ nó khỏi một cảnh mà cảnh vẫn đứng được thì ở cảnh đó nó chỉ là đồ độn.
- **Vì sao.** Lặp một hình đẹp ở mọi cảnh chỉ đổi chữ bên dưới thì clip thành slide có thương hiệu, không còn là phim.
- **Áp vào bộ máy.** Trước khi dựng, lập bảng cảnh (câu → chủ thể chính → loại cảnh) và soát 2 luật trên.
  *Vênh:* trong kiểu H, `DongThoiGian` là xương sống xuyên suốt theo mẫu, và *luật H thắng*. Dòng thời gian là **nền**, còn chủ thể của từng cảnh trên nền đó vẫn phải đổi.
- **Nguồn.** `OM/meta/bespoke-composition.md` (1.5 no hero-component spine), `OM/pipelines/explainer/scene-director.md` (Step 6 Variety), `OM/pipelines/explainer/executive-producer.md` (After SCENE_PLAN).

### 2.6 Tần suất đổi hình và thời lượng clip
- **Kỹ thuật.**
  - Short-form đổi hình mỗi **1–3 s**, tức 20–40 lần đổi mỗi phút. Không có khung nào đứng yên quá 3 s.
  - Bước dạo đầu, phần chuẩn bị có thể tăng tốc ×1,2–1,5. Phần trả lời giữ tốc độ ×1,0.
  - Thời lượng trên TikTok:
    - 21–34 s cho tỉ lệ xem hết cao nhất;
    - 60–180 s cho tổng thời gian xem lớn nhất, nhưng clip phải có cấu trúc giữ chân mạnh.

  Clip có phá nhịp mỗi 2–4 s giữ trung bình **58 %** người xem, clip MC đứng nói không phá nhịp chỉ **41 %**.
- **Áp vào bộ máy.** Khớp với luật đang có: không đứng yên > 3 s (E/F/G), hình đổi mỗi 2–4 s (H). *Luật đang có thắng.* OpenMontage chỉ bổ sung con số để giải thích vì sao.
- **Nguồn.** `OM/creative/short-form.md` (Pacing, Duration Strategy).

---

## 3. Số liệu và biểu đồ động

### 3.1 Cây chọn hình cho số liệu
- **Kỹ thuật.** Dừng ở dòng đầu tiên khớp:
  1. Dưới 3 con số → **thẻ số**, không vẽ biểu đồ (1–2 điểm trên biểu đồ trông trống). Dùng `TheSo`, `SoDem`, `SoNeon`, `TheSoToi`.
  2. Một con số cần nhấn → thẻ số to đầy khung, có cú bật, giữ **4–5 s**.
  3. Nhiều hơn 12 hạng mục → gộp thành top 5–7 cộng "Khác", rồi đi tiếp.
  4. So sánh các hạng mục → **cột**. Nhãn dài thì dùng **cột ngang**, rất hợp khung dọc.
  5. Xu hướng theo thời gian → **đường**.
  6. Phần của tổng → **vành khuyên ≤ 5 lát**, hoặc ẩn dụ `LuoiO` 100 ô (đã có, ưu tiên).
  7. Trước / sau → `CotSoSanh`, hoặc thẻ số kèm chênh lệch "+40 %".
  8. Tương quan → hai đường. Không dùng biểu đồ chấm tán xạ vì quá dày trên video.
- **Áp vào bộ máy.** `lop_chu` mới có `BieuDoCot` (cột đứng). Khi cần thì **thêm** `BieuDoNgang`, `BieuDoDuong`, `VanhKhuyen` theo khuôn của `BieuDoCot` (`.ve(fr, t)`, `ease`, `_dem`). Không sửa lớp cũ.
- **Nguồn.** `OM/creative/data-visualization.md` (Chart Type Decision Tree, When NOT to Use a Chart), `OM/pipelines/explainer/scene-director.md` (Stat Card Punch).

### 3.2 Mật độ tối đa trên video
- **Kỹ thuật.**

  | Dạng | Lý tưởng | Tối đa |
  |---|---|---|
  | Cột | 5–7 cột | 9 |
  | Đường | 5–12 điểm, nhãn chỉ ở đầu, cuối và đỉnh/đáy | 15 |
  | Vành khuyên | 3–5 lát | 6 (gộp lát < 5 % thành "Khác") |
  | Lưới chỉ số | 3–6 thẻ (2×2 hoặc 3×2) | 6 |
  | Sơ đồ quy trình (khung dọc) | 10–12 nút, 3–5 chữ/nút, nhãn cạnh 1–2 chữ | 12 |

  Biểu đồ cần hơn 30 s để đọc thì tách thành nhiều cảnh.
- **Làm tròn mạnh.** 1.234.567 → "1,2 triệu", kèm "khoảng" hoặc "~" như luật H.
- **Vì sao.** Người xem không dừng, không phóng to được. Mỗi điểm dữ liệu chỉ có 5–7 s để tranh sự chú ý.
- **Nguồn.** `OM/creative/data-visualization.md` (Data Density), `OM/creative/diagram-gen-usage.md` (Complexity Limits).

### 3.3 Ba kiểu chạy biểu đồ
- **Dựng dần** (mặc định). Hiện khung, trục và tiêu đề trước, rồi dữ liệu chạy vào.
  - Cột mọc từ đáy, lần lượt từ trái sang phải.
  - Đường vẽ từ trái sang phải.
  - Vành khuyên tô theo chiều kim đồng hồ từ hướng 12 giờ, lát lớn trước.
  - Số đếm lên.
- **Nhấn từng phần theo lời.** Cả biểu đồ hiện ở **30 % độ đậm**. Phần đang được đọc lên đủ màu và phóng **1,05×** trong 0,3–0,5 s, giữ 2–3 s, rồi chuyển sang phần kế.
  Khớp với luật "chữ hiện đúng lúc nói", dùng `t_tu(câu, chữ)`.
- **So sánh trước – sau.** Giữ trạng thái "trước" khoảng **2 s**, biến đổi sang "sau" trong 1–2 s, rồi nhãn chênh lệch (+40 %, −15 %) bật lên. Giữ 3–5 s.
- **Nguồn.** `OM/creative/data-visualization.md` (Animation Sequencing).

### 3.4 Thời gian biểu đồ
- **Kỹ thuật.** Theo OpenMontage:

  | Việc | Thời gian |
  |---|---|
  | Dựng biểu đồ | 2–4 s |
  | Nhấn một phần tử | 0,3–0,5 s |
  | Biến đổi so sánh | 1–2 s |
  | Đếm số | 1,5–2 s |
  | Nhãn bật | 0,2–0,3 s |

  Luật cứng: **biểu đồ dựng xong phải đứng ≥ 3 s đọc được** rồi mới chuyển cảnh.
- **Vênh.** Luật H là "biểu đồ mọc trong 0,8–1,2 s, số đếm đúng lúc giọng đọc tới", và `BieuDoCot` cho mỗi cột mọc 0,8 s, trễ 0,35 s. **Luật đang có thắng** về tốc độ mọc.
  Chỉ lấy thêm một ý: biểu đồ có ≥ 3 con số phải **giữ nguyên ≥ 3 s** sau khi mọc xong trước khi rời đi.
- **Nguồn.** `OM/creative/data-visualization.md` (Timing Rules).

### 3.5 Biểu đồ trung thực
- **Luật.**
  - Trục cột **bắt đầu từ 0**.
  - **Không vẽ biểu đồ 3D phối cảnh.** Khi nền bản đồ đang nghiêng, biểu đồ vẫn vẽ **phẳng sau `chieu_man`**, không vẽ vào `flat`.
  - Không dùng hai trục y khác thang. Luôn ghi đơn vị (%, tỷ, phút, ha).
  - Không cắt khung thời gian có lợi cho một luận điểm. Có cắt thì ghi rõ.
  - Biểu đồ nào cũng có tiêu đề và dòng nguồn.
- **Lưu ý.** `khoi_noi` và nhà mọc khối trên bản đồ là minh hoạ **vị trí**. Không dùng độ cao khối để so số liệu, trừ khi tỉ lệ chiều cao đúng với số.
- **Nguồn.** `OM/creative/data-visualization.md` (Misleading Charts, Universal Label Rules).

### 3.6 Màu biểu đồ
- **Luật.**
  - Tối đa **4–5 màu** mỗi biểu đồ, lấy từ bảng màu của kiểu đang dựng.
  - Điểm chính dùng màu nhấn của kiểu (vàng ở C/E/G, cam ở A/H), các điểm còn lại nhạt hoặc mờ 30–50 %. Đường nền hoặc mốc so sánh dùng nét đứt màu xám.
  - Không phân biệt chỉ bằng màu, nhất là đỏ – xanh lá (người mù màu không thấy). Phải kèm nhãn chữ hoặc biểu tượng. Cặp tăng/giảm ưu tiên **xanh dương – cam**.
  - Phần tử kề nhau có tương phản ≥ 3:1.
  - Đường lưới mờ hoặc bỏ hẳn.
- **Áp vào bộ máy.** Khớp với luật "mã màu nhất quán theo hạng mục" đang có. Khi nhấn, dùng tham số `mau_cot` của `BieuDoCot`.
- **Nguồn.** `OM/creative/data-visualization.md` (Color Usage, Accessibility).

### 3.7 Cỡ chữ tối thiểu trong biểu đồ (khung rộng 1080 px)
- **Kỹ thuật.**

  | Phần | Tối thiểu | Nên dùng |
  |---|---|---|
  | Tiêu đề | 32 px | 36–40 px |
  | Nhãn trục, giá trị | 24 px | 28 px |
  | Chú thích | 20 px | 24 px |
  | Nguồn | 16 px | 18 px |

- **Áp vào bộ máy.** `BieuDoCot` đang để tiêu đề **30 px**, hơi dưới ngưỡng. Khi dựng clip mới, truyền cỡ ≥ 32 hoặc sửa bằng tham số mới mặc định 30 để không đổi clip cũ.
  Nhãn 26 px, số 44 px và nguồn 19 px đều đạt.
- **Nguồn.** `OM/creative/data-visualization.md` (Font Size Minimums).

### 3.8 Ẩn dụ vật lý cho khái niệm trừu tượng
- **Kỹ thuật.** Đi 3 bước:
  1. Khái niệm trừu tượng → **một hành động vật lý** (kẹt, rò, dồn lại, lọc, đẩy, chìm).
  2. Hệ thống → **một vật đơn giản** (phễu, giếng, băng chuyền, cân, cổng, tảng đá).
  3. Nhân vật hoặc vật thể **thực hiện** hành động đó trên vật.

  Thử bỏ nhân vật đi: ẩn dụ vẫn đứng được thì nhân vật chỉ là trang trí, phải làm lại.

  Sáu khuôn hay dùng:

  | Khuôn | Diễn biến |
  |---|---|
  | Cỗ máy | nạp vào → quay → ra kết quả |
  | Trước / sau dồn tải | hỗn loạn → một hành động → có trật tự |
  | Hành trình có hố | đường vẽ dần → đi → rơi hố hoặc gặp nút |
  | Một tách thành nhiều | một nguồn tách ra N nhánh |
  | Đẩy đá | đẩy lên chậm → tới đỉnh → lăn nhanh |
  | Giếng | thả gàu vào đống nhiễu → múc đúng thứ cần |

- **Ngữ pháp màu.** Đen = cấu trúc. Cam = dòng chảy. Đỏ = vấn đề. Xanh dương = kết quả tốt. Giấy trắng hoặc kem để trống **≥ 35 %**, chủ thể chiếm 40–60 % khung.
- **Áp vào bộ máy.** Hợp với kiểu D (giấy kem, nét mực), kiểu H (chồng xu, nhà cho thuê) và linh vật kiểu B.
  *Theo gu anh:* "dòng chảy cam" vẽ bằng **dải hoặc chấm chạy dọc đường** như chấm xe ở kiểu giao thông, **không vẽ mũi tên**.
- **Nguồn.** `OM/creative/ink-theater.md` (The generic method, Mined archetypes, Color grammar), `OM/pipelines/explainer/scene-director.md` (Analogy Visualization).

### 3.9 Sơ đồ quy trình dựng từng bậc
- **Kỹ thuật.** Sơ đồ hiện từng tầng theo lời đọc. Bước đang nói **tô cam**, bước đã xong **xanh**, bước chưa tới **xám mờ 50 %**.
  Hướng đọc từ trên xuống cho quy trình, từ trái sang phải cho dòng thời gian, không đi từ dưới lên. Mỗi nút rộng **≥ 150 px**, đệm trong 15–20 px.
- **Áp vào bộ máy.** Vẽ bằng `hop_bo` + `chu_anh` trong `lop_chu`. Không cần cài Mermaid. Nối các nút bằng **đường thẳng mảnh hoặc chấm chạy**, không mũi tên rối.
- **Nguồn.** `OM/creative/diagram-gen-usage.md` (Progressive Building, Highlighting Current Step, Node Sizing, Layout Direction).

---

## 4. Chữ, độ tương phản, vùng an toàn

### 4.1 Vùng chết theo nền tảng (khung 1080×1920)
- **Kỹ thuật.**

  | Nền tảng | Trên | Dưới | Phải |
  |---|---|---|---|
  | TikTok | 108 px | 320 px (y > 1600) | 120 px (x > 960) |
  | Instagram Reels | 210 px | 310 px | 84 px |
  | YouTube Shorts | 120 px | 300 px | 96 px |
  | Facebook Reels | 100 px | 300 px | 60 px |

  **Vùng an toàn chung 900×1400 ở giữa khung:** x 90–990, y 260–1660.
- **Áp vào bộ máy.**
  - Luật đang có (trống 280 px trên, nội dung đến y 1540) đã nằm gọn trong vùng này, *giữ nguyên*.
  - Bổ sung một ý mới: **cột nút like/share bên phải** (x > 960, khoảng y 900–1600). Không đặt số liệu, nhãn hay ghim quan trọng ở đó. Đẩy tâm nội dung lệch trái 30–60 px nếu cần.
  - `TenKenh` ở góc phải trên y ≈ 98 nằm trong vùng chết trên. Đó chỉ là nhận diện kênh, *giữ như mẫu*.
- **Nguồn.** `OM/creative/typography.md` (Platform-Specific Safe Zones), `OM/creative/short-form.md`.

### 4.2 Cỡ chữ và số dòng
- **Cỡ chữ.**
  - Tiêu đề **60–90 px**.
  - Chữ thân **≥ 40 px**.
  - Phụ đề **≥ 42 px**, đậm.
  - Tiêu đề lớn hơn chữ thân **≥ 50 %**.
  - Không chữ nào dưới 40 px, trừ dòng nguồn và chú thích nhỏ.
- **Số dòng.**
  - Phụ đề tối đa **2 dòng**, mỗi dòng **≤ 30 ký tự**.
  - Chữ nổi (không phải phụ đề) tối đa 3 dòng, mỗi khối **3–5 từ**, đặt ở **40 % trên** của vùng an toàn. Vào bằng bật hoặc mờ dần **0,2–0,3 s**.
- **Áp vào bộ máy.** Các cỡ đang dùng đều đạt: `TieuDe` (78/60), `TieuDeSerif` (~74), `PhuDeKaraoke` (50), `PhuDeTrai` (44), `ChuTo` (96). Giữ nguyên.
- **Nguồn.** `OM/creative/typography.md` (Quick Reference, Text Sizing), `OM/creative/short-form.md` (Text & Captions).

### 4.3 Thời gian đọc
- **Kỹ thuật.**
  - Chữ đã vào xong phải **đứng yên ≥ 1 s cho mỗi 13 ký tự**. Dòng 30 ký tự cần ≥ 2,3 s.
  - Thẻ tiêu đề đứng 3–6 s.
  - Mỗi khối phụ đề đứng 1–7 s, giữa hai khối cách **2 khung**, lệch với tiếng **≤ 3 khung (0,1 s)**.
  - Lệch hình – tiếng cả clip **≤ 0,5 s**. Theo Mayer, hình và lời lệch nhau vài giây làm người xem hiểu kém đi khoảng 30 %.
- **Áp vào bộ máy.** `TieuDe` và `TheBao` không được bị thay trước mức thời gian trên. Mốc lấy từ `moc.json`, không đoán.
- **Nguồn.** `OM/creative/typography.md` (Text Animation Timing, Caption Timing), `OM/creative/storytelling.md` (Temporal Contiguity).

### 4.4 Độ tương phản và chữ trên hình nền
- **Kỹ thuật.** Tỉ lệ tương phản ≥ **4,5:1** (tốt nhất 7:1). Chữ lớn ≥ 3:1. Các cách đạt, theo độ chắc chắn giảm dần:
  1. Hộp đen 70–80 % sau chữ.
  2. Viền tối 2–4 px (`PhuDeVienDen`).
  3. Dải tối gradient sau vùng chữ (`dai_toi`).
  4. Tối cả nền 30–50 % khi khung nhiều chữ (`mo_nen`).
  5. Bóng đổ mềm. Cách này kém chắc nhất trên nền rối.
- **Với b-roll.** Không giảm độ mờ cả video (cả hai lớp cùng đục). Thay vào đó:
  - giảm sáng video còn khoảng 0,55 và giảm bão hoà còn khoảng 0,85;
  - thêm **vùng tối cục bộ** đúng cỡ khối chữ (khoảng rgba 7,7,12 ở 50 %);
  - đặt bóng mềm quanh chữ (blur 24 px, đen 80 %).
- **Vênh.** Kiểu H dùng `nen_broll(toi=0.30)` theo mẫu, *luật H thắng*. Chỉ thêm vùng tối cục bộ khi một khung đọc không rõ.
- **Theo gu anh.** Làm nổi chữ bằng **bóng tối mềm**, không bằng glow sáng lòe loẹt.
- **Nguồn.** `OM/creative/typography.md` (Contrast & Readability), `OM/core/hyperframes.md` (Bump stock-footage legibility, not opacity).

### 4.5 Font
- **Luật.**
  - Mỗi clip dùng **1–2 họ font**: một họ đậm cho tiêu đề, một họ trung tính cho chữ thân.
  - Chữ chuyển động dùng font không chân. Font có chân chỉ dùng cho thẻ tiêu đề (đúng với kiểu H).
- **Bẫy cần nhớ.** Bản font **rút gọn** (subset, như file woff2 tải từ Google Fonts) có thể thiếu ký tự. Khi đó chữ **lặng lẽ rơi về font khác** mà không báo lỗi.
  Chỉ dùng file TTF đầy đủ: Be Vietnam Pro và Noto Serif kèm trong `assets/fonts`. Soát ảnh thử với các chữ "Ớ Ữ Ặ Ỹ Ỷ ộ ừ".
  Cùng loại lỗi với luật Blender "Georgia thiếu Ớ" đã có.
- **Nguồn.** `OM/creative/typography.md` (Font Pairing Rules), `OM/creative/ink-theater.md` (font gotcha), `OM/core/hyperframes.md` (font fallback).

### 4.6 Phụ đề hoặc chữ trên hình: mỗi nội dung chỉ một vai
- **Kỹ thuật.** Chữ trên hình đã đọc nguyên văn lời (`ChuTo`, tiêu đề lặp đúng câu) thì **không** chạy thêm phụ đề cùng nội dung. Hai lớp chữ trùng nhau trông nghiệp dư.
  Phụ đề chỉ thêm vào khi nó mang thứ lời nói không mang được, như con số, tên riêng hay nguồn.
- **Vênh.** OpenMontage nói phụ đề là bắt buộc vì 80–85 % người xem tắt tiếng. Kiểu H và E không có phụ đề theo mẫu, *luật đang có thắng*.
  Bù lại, ở kiểu không có phụ đề, **tiêu đề và đồ hoạ phải mang đủ ý khi tắt tiếng**. Soát bằng cách xem ảnh ghép không có tiếng.
- **Nguồn.** `OM/meta/bespoke-composition.md` (Captions vs on-screen text), `OM/creative/short-form.md` (Mandatory Captions).

### 4.7 Chữ cần chính xác phải vẽ bằng code
- **Luật.** CTA, tên kênh, tên thương hiệu, số liệu, địa chỉ: **không để ảnh AI vẽ chữ** vì ảnh AI hay viết sai. Mọi chữ phải in bằng `lop_chu` hoặc các lớp `phong_cach_*`.
  Ảnh AI (nếu có) phải là ảnh không chữ, và vẫn ghi "ảnh minh hoạ AI" như luật đang có.
- **Nguồn.** `OM/pipelines/explainer/scene-director.md` (Common Pitfalls), `OM/pipelines/explainer/asset-director.md` (Common Pitfalls).

---

## 5. Chọn công cụ / runtime hoạt hình

OpenMontage chọn giữa Remotion (React), HyperFrames (HTML/GSAP) và FFmpeg. Skill này **không cần** hai runtime web đó. Bộ máy Python khung-theo-khung (`dung.xuat`) đã tất định và khớp mốc từng chữ. Bảng chọn đổi sang công cụ của mình:

| Nhu cầu | Dùng | Ghi chú |
|---|---|---|
| Bản đồ, chữ, biểu đồ, vector 2D (kiểu A, C–H, giao thông) | Python + OpenCV/PIL (`bando`, `lop_chu`, `phong_cach_*`) | mặc định |
| Quan hệ **không gian chính là khái niệm** (khối, linh vật, cảnh 3D) | Blender (kiểu B) | Mặc định là 2D. 3D chậm hơn 5–10 lần, chỉ dùng khi cần. |
| Đồ thị hàm, hệ trục, hình học, công thức | Manim (nếu cài) | Render 60 fps rồi hạ về 30. Viết công thức 1,5–2 s, tạo hình 0,8–1,2 s, chờ 1–2 s sau khi lộ. |
| Sơ đồ quy trình | tự vẽ trong `lop_chu` (xem 3.9) | Mermaid chỉ cần khi sơ đồ > 8 nút |
| Hiệu ứng chữ HTML/CSS phức tạp | không dùng | chỉ cân nhắc nếu anh yêu cầu đúng kiểu đó |

Lý do và cách giữ bộ máy ổn:
- **Tất định.** Không gọi `random` theo khung (khung render ở nhiều tiến trình `spawn` sẽ ra kết quả khác nhau → nhấp nháy). Dùng `np.random.default_rng(seed)` cố định, như `bando.py` đã làm.
- **Thời lượng cảnh.** Lấy từ `moc.json` của cảnh đó, không suy từ tổng độ dài clip. Lỗi số 1 của Remotion là đọc nhầm độ dài cả clip thay cho độ dài cảnh.
- **Video làm nền** (b-roll kiểu H). Mã hoá lại với keyframe dày `-g 30 -keyint_min 30 -sc_threshold 0` trước khi đọc theo khung, để tua nhanh và không bị đứng hình.
- **FPS.** Giữ 30 fps (luật đang có). 60 fps chỉ cần cho cảnh cuộn giao diện.

Nguồn: `OM/meta/animation-runtime-selector.md`, `OM/creative/animation-pipeline.md` (Frame Rate), `OM/creative/manim-usage.md` (2D vs 3D, Animation Timing), `OM/core/remotion.md` (Critical Constraints), `OM/core/hyperframes.md` (dense keyframes), `OM/meta/bespoke-composition.md` (Determinism).

---

## 6. Gu ("taste") trước khi dựng

### 6.1 Một câu "đọc thiết kế" cho từng clip
- **Kỹ thuật.** Trước khi chọn kiểu, viết một câu nói clip **phải cho cảm giác gì và vì sao**, gắn với khán giả, nền tảng và chủ đề.
  - Câu tốt: "Giải thích kẹt xe cho dân đi làm Thủ Đức: rõ như bản đồ chỉ đường, căng nhẹ, số liệu dễ kiểm."
  - Câu dở, chỉ toàn tính từ: "hiện đại, sạch, điện ảnh."
- **Áp vào bộ máy.** Ghi câu này vào docstring file dựng, cạnh danh sách nguồn số liệu.
- **Nguồn.** `OM/meta/taste-direction.md` (Make a Design Read).

### 6.2 Ba núm vặn 1–10
- **Kỹ thuật.** Ba núm: **đa dạng hình**, **cường độ chuyển động**, **mật độ thông tin**.
  - Chuyển động cao, thông tin thấp → nhịp ngắn, chữ to, ít chú thích.
  - Thông tin cao, chuyển động thấp → khung ổn định, biểu đồ dựng dần, giữ lâu.
  - Đa dạng cao → cần neo chung để clip không rời rạc: cùng font, cùng bảng màu, cùng âm báo.

  Gợi ý mặc định (em tự đặt, chỉnh theo từng clip):

  | Kiểu | Đa dạng | Chuyển động | Thông tin |
  |---|---|---|---|
  | C | 4 | 4 | 6 |
  | A | 5 | 5 | 5 |
  | B | 6 | 7 | 2 |
  | D | 6 | 4 | 3 |
  | E | 3 | 4 | 4 |
  | F | 4 | 6 | 6 |
  | G | 3 | 3 | 7 |
  | H | 5 | 5 | 6 |
  | Giao thông | 5 | 6 | 5 |

- **Luật đi kèm.**
  - Mật độ ≤ 4 thì không dồn nhiều chú thích.
  - Đa dạng ≥ 4 thì không dùng một chuyển cảnh cho mọi lần cắt.
- **Nguồn.** `OM/meta/taste-direction.md` (Set the Three Dials, Anti-Default Checklist).

### 6.3 Thử "đổi tiêu đề"
- **Kỹ thuật.** Hỏi: thay tiêu đề đi thì clip này có thành clip của chủ đề khác được không? Được thì hướng hình còn quá chung.
  Mỗi clip cần **một thiết bị đặc trưng gắn với chủ đề** (nét mực ray → que xiên, chấm xe dồn từ hẻm, chồng xu nợ), xuất hiện ở 1–2 nhịp đỉnh.
  Cho phép tối đa **20 % số cảnh** cố ý lệch phong cách để tạo bất ngờ, ví dụ một cảnh đổi màu hoặc đổi kiểu chữ.
- **Nguồn.** `OM/meta/taste-direction.md` (Review Hooks), `OM/meta/bespoke-composition.md` (Distinctness review), `OM/pipelines/explainer/proposal-director.md` (3g Playbook Violation Budget).

### 6.4 Danh sách "mẫu xấu" phải tránh
- **Từ OpenMontage.**
  - Gradient tím kiểu AI, hoặc xanh công sở không có lý do.
  - Cùng một chuyển cảnh ở mọi chỗ.
  - Chuyển động làm khó nghe lời.
  - Chú thích dày đặc.
  - Slide toàn chữ.
  - Biểu đồ 3D.
  - Nảy hoặc xoay vô cớ trên số liệu.
  - Đường lưới trang trí.
  - Chữ tối trên nền tối.
- **Gu của anh** (luật đang có, ưu tiên cao nhất):
  - **không mũi tên rối**;
  - **không glow/flare lòe loẹt**;
  - **chữ tiếng Việt đủ dấu**;
  - **chữ không dính sát**: giãn dòng ≥ 1,3 lần cỡ chữ, khối chữ cách nhau đủ thở;
  - ảnh thật phải đúng chỗ và đúng thời điểm;
  - không lấy ô bản đồ Google.
- **Nguồn.** `OM/meta/taste-direction.md` (Anti-Default Checklist), `OM/creative/data-visualization.md` (Pitfalls), `OM/creative/typography.md` (line spacing 1,3×).

---

## 7. Âm thanh

- **Mức âm.**
  - Giọng là chính.
  - Nhạc short-form thấp hơn video dài, khoảng **−22 đến −26 dB** so với đỉnh giọng. Hiệu ứng âm −18 đến −14 dB, ngắn (pốp, vút).
  - Nén nhạc theo giọng: attack khoảng 200 ms, release khoảng 500 ms.
  - Chuẩn **−14 LUFS**, đỉnh thật ≤ −1 dBTP.
  - *Vênh:* `dung.tron_tieng` dùng `nhac_db=-21`, sidechain attack 20 / release 350, TP −1,5. **Giữ nguyên.** TP −1,5 chặt hơn yêu cầu và đã được duyệt qua các clip.
- **Nhịp nhạc.** Giải thích 90–110 BPM, năng lượng 120–140 BPM. Nhạc vào **ngay từ khung đầu**, không có đoạn intro im lặng.
  *Luật nhạc của anh thắng:* mỗi clip một bài mới, mood sang trọng, thể thao, hiện đại. BPM chỉ để tham khảo khi chọn bài.
- **Âm chuyển cảnh.** Vào trước hình 10–20 ms.
- **Nguồn.** `OM/creative/short-form.md` (Audio), `OM/pipelines/explainer/edit-director.md` (Audio Layers), `OM/creative/animation-pipeline.md` (Audio leads visual).

---

## 8. Soát sau khi xuất (bổ sung cho bước 6 trong SKILL.md)

1. **`ffprobe` trước tiên.** Phải có luồng hình 1080×1920 @ 30 fps và **có luồng tiếng**. Độ dài lệch kế hoạch ≤ ±5 %. Không có tiếng thì dừng, sửa rồi xuất lại.
2. **Trích khung giữa từng cảnh**, ngoài ảnh ghép 1 khung/2 s đã có, để xem đúng lúc mỗi phần tử đã dựng xong.
3. **Nghe lại bằng máy.** Chạy faster-whisper trên **file đã xuất**, không phải trên `giong.wav`.
   - Số chữ nhận được phải ≥ **80 %** số chữ kịch bản.
   - Chữ cuối cùng phải khớp câu cuối (không bị cắt đuôi).
   - Ra 0 chữ nghĩa là tiếng câm.
4. **Xem cỡ điện thoại.** Thu ảnh khung về **360×640** rồi đọc thử. Chữ nào phải căng mắt thì tăng cỡ hoặc tăng tương phản.
5. **Bitrate.** Kiểm `bit_rate`. Nền tảng nén mạnh bản dưới khoảng 5 Mbps.
   CRF 17 (luật đang có) thường đủ. Cảnh bản đồ ít chi tiết có bitrate thấp là bình thường, không cần ép.
6. **Báo cáo gọn khi giao:** độ dài, độ phân giải, dung lượng, có tiếng hay không, số chữ nghe lại / số chữ kịch bản, các lỗi thấy được và đề xuất sửa.

Nguồn: `OM/pipelines/explainer/compose-director.md` (Step 6), `OM/core/remotion.md` (Post-Render Verification Protocol), `OM/pipelines/explainer/executive-producer.md` (Final QA), `OM/creative/short-form.md` (Upload Specs, Test on phone).

---

## 9. Checklist soát trước khi giao (gộp OpenMontage + luật đang có)

**Kịch bản**
- [ ] Hook ≤ 25 chữ, có số liệu hoặc sự kiện có nguồn, không chào hỏi, mở ra một câu hỏi.
- [ ] Ý nối bằng "nhưng / vì vậy", không có chuỗi "và rồi". Mỗi 30–45 s tối đa 1 khái niệm mới.
- [ ] Số chữ trong ngân sách ~4,3 chữ/s (60 s ≈ 230–260 chữ). Không câu nào dài hơn dự kiến > 15 %.
- [ ] Mọi con số có nguồn chính thống, ghi trong docstring và dòng `Nguon`. Số đo được trên OSM thì đã đo. Có "khoảng / ~" khi làm tròn.
- [ ] Mỗi câu có `"hinh"` (bật lúc chữ nào) và `"may"`, tả bằng hình chứ không bằng tính từ.
- [ ] Kết gọi lại hook (vòng lặp), có câu hỏi tương tác hoặc CTA, câu hỏi giữ ≥ 2 s.

**Hình và nhịp**
- [ ] Khung 0 có chuyển động, chữ hook hiện ≤ 0,5 s, giọng vào ngay.
- [ ] Không khung nào đứng yên > 3 s. Hình đổi mỗi 1–4 s theo kiểu.
- [ ] ≥ 3 loại cảnh, không quá 3 cảnh liền nhau cùng loại. Cảnh liền nhau khác chủ thể chính.
- [ ] Chỉ 2–3 loại chuyển cảnh, mỗi loại đúng nghĩa. Đổi cảnh trước câu mới khoảng 0,15 s (kiểu B), chuyển cảnh bắt đầu sau khi câu cuối của mục đọc xong (kiểu D).
- [ ] Phần tử vào so le 0,1–0,2 s, ≤ 3–4 phần tử mới cùng lúc. Lộ xong thì giữ 1,5–3 s.
- [ ] Chuyển động không dùng tuyến tính. Có ≥ 3 kiểu đường cong. Bật nảy vượt đích ~10 %.
- [ ] Thiết bị đặc trưng của clip chỉ ở 1–2 nhịp đỉnh. Qua được phép thử "đổi tiêu đề".

**Số liệu và biểu đồ**
- [ ] < 3 số thì dùng thẻ số. Cột ≤ 7, đường ≤ 12 điểm, vành khuyên ≤ 5 lát, sơ đồ dọc ≤ 12 nút.
- [ ] Trục cột từ 0, biểu đồ phẳng (vẽ sau `chieu_man`), có đơn vị, tiêu đề, nguồn.
- [ ] Điểm chính dùng màu nhấn, phần còn lại mờ. Không phân biệt chỉ bằng đỏ – xanh lá. ≤ 5 màu.
- [ ] Biểu đồ ≥ 3 số đứng yên ≥ 3 s sau khi mọc. Số đếm lên đúng lúc giọng đọc tới.
- [ ] Chữ biểu đồ: tiêu đề ≥ 32 px, nhãn ≥ 24 px, nguồn ≥ 16 px.

**Chữ**
- [ ] Mọi chữ trong vùng 900×1400 (x 90–990, y 260–1660). Theo luật đang có: trên 280 px trống, nội dung tới y 1540. Không đặt thứ quan trọng ở x > 960 vùng y 900–1600.
- [ ] Tiêu đề 60–90 px, chữ thân ≥ 40 px, phụ đề ≥ 42 px đậm, ≤ 2 dòng, ≤ 30 ký tự/dòng.
- [ ] Chữ đứng ≥ 1 s cho mỗi 13 ký tự. Lệch tiếng ≤ 0,1 s.
- [ ] Tương phản ≥ 4,5:1, đạt bằng viền tối, dải tối hoặc hộp đen, không bằng glow.
- [ ] Đủ dấu tiếng Việt (soát "Ớ Ữ Ặ Ỹ"), font TTF đầy đủ, 1–2 họ font.
- [ ] Chữ không dính sát (giãn dòng ≥ 1,3×, khối chữ cách nhau đủ thở), không đè logo hoặc tiêu đề.
- [ ] Không lặp đôi phụ đề với chữ đọc nguyên văn. Kiểu không phụ đề vẫn hiểu được khi tắt tiếng.
- [ ] CTA, tên, số liệu in bằng code, không nằm trong ảnh AI.

**Ảnh và bản đồ**
- [ ] Ảnh thật đúng chỗ (≤ ~20 m khi ghi tên đường), đúng thời điểm (≥ 2023), có tác giả, giấy phép, tháng/năm. Ảnh AI ghi "ảnh minh hoạ AI". Thiếu ảnh thì báo anh.
- [ ] Không có mũi tên rối, không glow/flare lòe loẹt. Ghim và biển bị chiếu lên vùng tiêu đề thì đã ẩn.
- [ ] Nguồn bản đồ chữ nhỏ trên khung (Esri/Maxar, OSM…).

**Âm và xuất**
- [ ] Nhạc là bài mới (luật nhạc của anh), vào từ khung đầu, nén theo giọng, ngắt trước câu chốt nếu kịch bản có.
- [ ] `ebur128`: I ≈ −14 LUFS, TP ≤ −1,5 dBTP.
- [ ] `ffprobe`: 1080×1920, 30 fps, **có tiếng**, độ dài ±5 %.
- [ ] Nghe lại bằng faster-whisper trên file xuất: ≥ 80 % số chữ, chữ cuối đủ.
- [ ] Đã xem ảnh ghép 1 khung/2 s, khung giữa từng cảnh, và ảnh thu nhỏ 360×640.
