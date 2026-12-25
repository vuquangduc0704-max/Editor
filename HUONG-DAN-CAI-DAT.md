# Cài con AI dựng video Editor trên máy mới (Windows 10/11)

## Cách cài
1. Tải repo về máy, chọn **một** trong hai cách:
   - Vào https://github.com/vuquangduc0704-max/Editor → nút **Code** → **Download ZIP** → giải nén (ví dụ `D:\Editor`).
   - Hoặc nếu máy đã có Git: `git clone https://github.com/vuquangduc0704-max/Editor.git D:\Editor`
     (dùng cách này thì lần sau chạy lại file cài là tự cập nhật bản mới).
2. Trong thư mục vừa có, bấm đúp **`CAI-DAT-EDITOR.bat`**.
   - Windows hiện "Windows protected your PC": bấm **More info** → **Run anyway**.
   - Có hỏi đồng ý (Y/N): gõ `Y` rồi Enter.
3. Đợi đến khi hiện chữ **XONG** (10–30 phút tuỳ mạng). Đừng tắt cửa sổ giữa chừng.
4. Mở PowerShell **mới** rồi dán dòng lệnh mà màn hình cài báo, dạng:
   ```
   cd "D:\Editor"; claude
   ```
5. Lần đầu: đăng nhập tài khoản Claude trên trình duyệt, chọn **Yes, I trust this folder**.

Chỉ cần cắt ghép cơ bản (không dùng OpenMontage đầy đủ) thì cài nhanh hơn:
`CAI-DAT-EDITOR.bat -CoBan` (chỉ đủ cho `/rough-cut`, các skill khác cần bản cài đầy đủ)

## File cài tự làm
| Bước | Việc |
|---|---|
| 1–3 | Kiểm tra winget, cài Git, cài Claude Code và thêm lệnh `claude` vào PATH |
| 4 | Cài FFmpeg + FFprobe (bản full, có libx264) |
| 5 | Dùng Python 3.10+ có sẵn hoặc cài Python 3.12 |
| 6 | Cập nhật mã nguồn từ GitHub, tạo thư mục `input\` và `output\` |
| 7–9 | Cài Node.js LTS, thư viện Python của OpenMontage và mọi skill (`OpenMontage\.venv`), bộ lọc tạp âm giọng, Piper TTS, Blender 4.5, Remotion composer |
| 9b | Hỏi có tải ~36 GB model cho phim drama kiểu người AI không (Enter = không; kiểu hoạt hình dùng được ngay) |
| 10 | Tạo `OpenMontage\.env` từ mẫu để anh tự điền API key |
| cuối | Chạy thử skill rough-cut, kiểm đủ thư viện các skill và nạp công cụ OpenMontage |

Chạy lại file này bao nhiêu lần cũng được: phần nào có rồi thì bỏ qua hoặc cập nhật, `.env` đã có thì giữ nguyên.

## Dùng
Mở Claude Code **trong thư mục Editor** (skill nằm ở `.claude\skills\` của repo, mở chỗ khác Claude không thấy):
- `/rough-cut dựng clip trong input thành bản dọc 9:16`
- `/openmontage-video dựng video từ thư mục D:\Tu lieu\Xe A`

Bỏ video vào `input\`, bản xuất nằm ở `output\`.

## Gói bí mật: sổ giao thức, trí nhớ Claude, API key
Repo đang **công khai**, nên các thứ riêng tư được mã hoá AES-256 bằng mật khẩu anh tự đặt rồi mới đưa lên,
nằm ở `bi-mat\ca-nhan.enc`. Không có mật khẩu thì không ai đọc được. Mật khẩu **không lưu ở đâu cả**: quên là mất.

- **Máy cũ:** điền API key vào `OpenMontage\.env` (nếu có), bấm đúp **`DONG-GOI-BI-MAT.bat`**, đặt mật khẩu (ít nhất 10 ký tự, nên dài),
  rồi đẩy file `bi-mat\ca-nhan.enc` lên GitHub.
- **Máy mới:** `CAI-DAT-EDITOR.bat` sẽ hỏi có mở gói không, gõ `Y` rồi nhập mật khẩu. Hoặc bấm đúp **`MO-GOI-BI-MAT.bat`**.
  Gói đặt `CLAUDE.md`, `giao-thuc-anh-em.md` vào `C:\Users\<tên>\.claude\`, trí nhớ vào `.claude\projects\...\memory\`,
  API key vào `OpenMontage\.env`. File cũ khác nội dung được giữ bản sao `.bak-<ngày giờ>`.
- Có thay đổi sổ giao thức / API key: đóng gói lại và đẩy lên bản mới.

## Không có trên GitHub — tự mang sang
- **Video, ảnh tư liệu, bản xuất** (`input\`, `output\`).
- **CapCut và kết nối CapCut với Claude (CapCut MCP)**: cài riêng; chưa có thì vẫn dựng ra file MP4/MOV bình thường.
- **Card NVIDIA**: không bắt buộc, nhưng không có thì phần 3D chạy chậm hơn nhiều.

## Gặp lỗi
- Dòng chữ đỏ `LOI`: chụp màn hình gửi người hỗ trợ, hoặc mở Claude Code trong thư mục Editor và nhờ sửa.
- `claude is not recognized`: đóng PowerShell, mở cửa sổ mới rồi thử lại.
- Không có winget: mở Microsoft Store, cài **App Installer**, rồi chạy lại.
