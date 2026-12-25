# _mau — bộ máy màu dùng chung (không phải skill)
- `mau.py`: công thức màu (json) → LUT → ffmpeg; đo thống kê, khớp màu, tìm mặt, ảnh soát. `nen_log.py`: đường cong Log + gamut. `kiem_tra.py`: đối chiếu colour-science.
- Dùng cho: color-correction, color-grading, color-match, color-reference, skin-tone, color-mask, lut-creator, log-convert, color-qc.
- Bẫy đã gặp (25/12/2026): `lut3d` của ffmpeg bỏ qua `DOMAIN_MIN` ≠ 0; nén gamut phải làm trong ánh sáng tuyến tính; trắng gần cháy đưa về xám trước khi cân trắng (chỉ khi gần trắng, kẻo đỏ hoá xám); đường cong lên trắng dốc quá 1,35 làm trắng loang màu.
- `data/face_detection_yunet_2023mar.onnx`: OpenCV YuNet, MIT.
