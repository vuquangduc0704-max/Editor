# Editor
Chỉnh sửa cắt ghép hình ảnh video

## OpenMontage

Mở thư mục `Editor-main` trong Codex và gọi `$openmontage-video`. Ví dụ:

> Dùng $openmontage-video để cắt clip trong input thành bản dọc 9:16 và lưu MP4 vào output.

Cắt ghép cơ bản chạy cục bộ bằng FFmpeg và FFprobe. Các quy trình dựng đầy đủ,
motion graphics và tạo media theo nhà cung cấp dùng mã nguồn trong
[`OpenMontage/`](OpenMontage/). Xem [hướng dẫn thiết lập](OpenMontage/README.md#quick-start)
để cài các phụ thuộc cần cho quy trình anh chọn.

Nguồn OpenMontage được nhập từ bản GitHub `2e003e65fa99a0f329478a2c1cdcf26bc481933a`.
