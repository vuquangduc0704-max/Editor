# Quy trình âm thanh giọng MC — lý thuyết + bảng lỗi

## 1. Thứ tự chuỗi và lý do
1. **Sửa lỗi nguồn trước khi khử ồn**: ù điện, rền gió dưới 80 Hz, kịch đỉnh, tiếng tách. Mạng khử ồn AI học trên giọng sạch + ồn tự nhiên;
   tiếng ù tuần hoàn và méo kịch đỉnh làm nó giữ lại như thể là giọng.
2. **Khử ồn** (DeepFilterNet). Giới hạn mức giảm (`-a`), không để 100 dB: giảm hết cỡ thì phụ âm đuôi (s, x, t, ch) và hơi thở bị ăn,
   giọng nghe "robot"/đặc. Mức giảm = nền ồn − đích, có trần. Post-filter beta ≤ 0,04 (anh chê méo với beta 0,15 + gate cứng, 19/11/2026).
3. **Hạ ồn dư trong khoảng nghỉ** bằng expander (tỉ lệ 1:2, sàn -14 dB), KHÔNG gate cứng (đóng/mở → ồn "bập bùng" theo từng chữ).
4. **EQ sau khử ồn**: EQ trước thì nâng luôn cả ồn ở dải đó. Chỉ cắt dải thấp/trung thấp (không bơm trầm — bơm trầm làm giọng đục và nổi rền),
   chỉ thêm dải rõ 2–5 kHz (tai nhạy nhất, là nơi phụ âm tiếng Việt phân biệt chữ).
5. **Khử xì sau EQ**: thêm rõ làm s/x/ch rít hơn, nên de-ess phải đứng sau.
6. **Nén rồi mới chuẩn độ to**: nén làm giọng đều (chữ cuối câu không chìm), chuẩn độ to sau cùng, chặn đỉnh cuối chuỗi.

## 2. Đích phổ giọng (EQ thích nghi)
Phổ giọng dài hạn chuẩn (LTASS, Byrne 1994), mức octave so với dải 1 kHz, nâng nhẹ 2–4 kHz cho giọng "phát thanh":
`125 +4 · 250 +6,5 · 500 +5 · 1k 0 · 2k -3 · 4k -5,5 · 8k -10` (dB).
Đo phổ trên khung có giọng (cao hơn nền ≥ 12 dB) sau khử ồn → lệch quá 1,5 dB thì chỉnh, mọi chỉnh kẹp ±4 dB, Q rộng (0,9–1,2) cho tự nhiên.

## 3. Độ to
| Chỗ | Đích |
|---|---|
| Giọng riêng (stem, file giao) | -16 LUFS, đỉnh ≤ -1,5 dBTP |
| Gắn vào build edit-auto365 | -20 LUFS (build chuẩn tiếp -17 rồi mix) |
| Bản mix cuối TikTok/Reels/YouTube | -14 LUFS, TP -1,5 (edit-auto365 `final_mix` lo) |
| Nhạc nền dưới giọng | thấp hơn giọng 18–22 LU khi MC nói (duck) |

## 4. Tiêu chí soát (tầng 7)
- Nền ồn khoảng nghỉ thấp hơn độ to giọng **≥ 40 LU** (đo theo tương đối, không theo dBFS tuyệt đối — vì sau chuẩn độ to, ồn lên theo).
- SNR (giọng p90 − nền) ≥ 32 dB. Không còn mẫu kịch đỉnh. Đỉnh ≤ -1 dBTP.
- Tỉ lệ khung có giọng không giảm > 20 % so với gốc (giảm nhiều = lọc ăn chữ).
- Lỗ 10 ms im tuyệt đối (lỗi DeepFilterNet) đã vá; > 40 lỗ → nghe lại chỗ đó.
- Mạng AI gỡ > 6 LU năng lượng = **không có giọng** (giọng MC thật chỉ mất ~1 LU) → không khuếch đại.

## 5. Bảng lỗi hay gặp → cách xử lý
| Nghe thấy | Ảnh phổ | Nguyên nhân | Xử lý |
|---|---|---|---|
| ồn xì đều, quạt, điều hoà | mảng mịn đều mọi lúc | ồn nền tĩnh | tầng 2 tự xử; còn → `--muc manh` |
| ù "uuu" trầm | vạch ngang thẳng 50/100/150 Hz | điện, đèn, sạc | tầng 1 tự chặn khi nhô > 10 dB |
| giọng "robot", đặc, mất đuôi chữ | hài âm đứt khúc, vùng cao bị khoét | lọc quá tay | `--muc nhe`; không chạy 2 lượt lọc AI |
| ồn bập bùng theo chữ | ồn lúc có lúc không | gate cứng / lọc 2 lần (CapCut + máy) | tắt "Giảm tiếng ồn" CapCut cho track đã xử lý |
| rè, vỡ ở chữ to | đỉnh bằng phẳng, sọc dọc | thu quá to (kịch đỉnh) | tầng 1 adeclip vá được phần nhẹ; báo anh hạ gain lần quay sau |
| lách tách | vạch dọc mảnh | dây mic, mic chạm áo | tầng 1 adeclick (khi đo thấy) |
| giọng đục, ồm | dải 200–400 Hz dày | mic sát miệng, phòng nhỏ | EQ tự cắt 280 Hz |
| giọng mỏng, tối, không rõ chữ | 2–5 kHz mờ | mic cài áo bị che, mic rẻ | EQ tự thêm rõ 3,2 kHz (tối đa +4) |
| s/x rít | đốm sáng 5–9 kHz | giọng xì + thêm rõ | tầng 5 de-ess tự mạnh lên theo độ xì |
| vang phòng | đuôi mờ kéo sau mỗi chữ | phòng trống, tường cứng | DeepFilterNet giảm được 1 phần; nặng → báo anh quay lại / dùng mic gần |
| gió ngoài trời | mảng dày < 200 Hz, giật cục | mic không có lông chắn gió | highpass + lọc AI; nặng → dùng tiếng mic dự phòng |
| tiếng máy/người nói nền có cao độ | vạch hài phẳng không đổi | máy nén khí, máy mài, người khác nói | lọc AI có thể coi là giọng → cắt khúc đó / che bằng nhạc |

## 6. Mẹo thu âm để anh/ekip quay đỡ phải cứu (rút từ số đo VF3 09/12/2026)
- Nguồn Sony VF3 thu **-7 LUFS, đỉnh sát 0** → quá nóng, dễ kịch đỉnh. Đặt gain sao cho giọng to nhất đỉnh khoảng **-12…-6 dBFS**.
- Mic cài áo: cài cách miệng 15–20 cm, không để vải/cổ áo cọ; ngoài trời luôn gắn lông chắn gió.
- Ghi 3–5 giây "phòng im" trước khi MC nói (để đo nền ồn chuẩn).
- Tắt quạt/máy nén khí gần chỗ quay nếu được; tránh đứng sát tường kính/tường trơn (vang).

## 7. Đo đã kiểm (09/12/2026, máy anh: i7-14700K, RTX 4060)
| File | Gốc: nền so giọng / SNR | Mức | Sau: nền so giọng / SNR | KQ |
|---|---|---|---|---|
| VF3 C9859 (xưởng ồn) | -17 LU / 18 dB | manh 34 dB | -40 LU / 40 dB | ĐẠT |
| VF3 C9878 | -18 LU / 18 dB | manh 34 dB | -41 LU / 40 dB | ĐẠT |
| VF3 C9869 | -24 LU / 25 dB | vua → tự nâng manh | -43 LU / 43 dB | ĐẠT |
| VF3 C9851 | -25 LU / 26 dB | vua | -41 LU / 41 dB | ĐẠT |
| VF3 C9874 | -26 LU / 27 dB | vua | -42 LU / 42 dB | ĐẠT |
| VF6 Pocket 0198 (không giọng) | — | — | không khuếch đại | KHÔNG THẤY GIỌNG |
Chạy cả thư mục Sony VF3 (113 file, ~15 phút): **19 file MC (C9855–C9881): 17 ĐẠT, 2 sát ngưỡng (-38 LU, mức manh đã kịch trần)** ·
84 file thi công/hoàn thiện không có lời → KHÔNG THẤY GIỌNG đúng (không khuếch đại ồn) · vài file thi công có thợ nói chuyện → CẦN NGHE LẠI (không phải giọng MC).
Lỗi đã sửa khi thử: deep-filter không đọc WAV 24-bit (TooWide) → đầu vào 16-bit; `-ac 1` cộng dồn 2 kênh → báo sai kịch đỉnh → trộn trung bình;
expander đo theo đỉnh sóng không bao giờ chạy → đo RMS; ngưỡng acompressor < -60 dB với giọng rất nhỏ → kẹp.
