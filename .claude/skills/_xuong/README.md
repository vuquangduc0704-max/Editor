# _xuong — bộ máy dùng chung (không phải skill)
- `canh3d.py` (chạy trong Blender 4.5) + `blender_chay.py`: `3d-product`, `3d-exploded`, `3d-cinematic`, `3d-explain`. `nhan3d.py`: nhãn tiếng Việt.
- `lop2d.py`: `motion-graphics`, `motion-text`, `vfx-auto`. Font + logo lấy từ `typo-lower-third`.
- Cần: Python 3.10+ (numpy, opencv-python, Pillow), ffmpeg, Blender 4.5 LTS (`CAI-DAT-EDITOR.bat` bước 8b). Python: `OpenMontage\.venv\Scripts\python.exe` trong repo; máy anh: `E:\ClipAi_venv\Scripts\python.exe`.
- Sửa ở đây là ảnh hưởng nhiều skill → sửa xong chạy `--xem` của cả 7 skill.
- `use_persistent_data` phải TẮT: bật lên nhanh hơn ~0,35 s/khung nhưng file 3D ngoài bị chớp đen 1 khung khi linh kiện vừa dừng (22/12/2026).
