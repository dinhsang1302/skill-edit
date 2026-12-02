# Skill Edit

**Skill dựng video tự động cho Claude Code.** Đưa vào clip quay thô, nhận về video hoàn chỉnh: cắt gọn, phụ đề, chữ nhấn, nhạc nền, theo đúng phong cách bạn muốn.

## Tính năng
- **Dựng theo phong cách riêng.** Mô tả bằng lời hoặc đưa clip mẫu, Claude học theo và áp cho mọi video sau.
- **Cắt gọn tự động.** Nhận giọng tiếng Việt, bỏ khoảng lặng, giữ mạch nói tự nhiên.
- **Phụ đề và chữ động.** Phụ đề có từ khoá nổi bật; chữ nhấn với nhiều kiểu hiện (mờ, nảy, trượt, trồi).
- **Âm thanh chuẩn.** Nhạc nền có giấy phép, tự nhỏ khi có giọng nói, âm lượng chuẩn nền tảng (-14 LUFS).
- **Mọi khung hình.** Ngang 16:9 (YouTube, Facebook) và dọc 9:16 (TikTok, Reels, Shorts).
- **Xem trước, sửa bằng lời.** Duyệt bản nháp, góp ý bằng câu nói, mỗi lần sửa là một phiên bản mới.

## Cài đặt
**1. Tải skill**
```bash
# macOS
git clone https://github.com/dinhsang1302/skill-edit ~/.claude/skills/skill-edit
```
```powershell
# Windows
git clone https://github.com/dinhsang1302/skill-edit "$env:USERPROFILE\.claude\skills\skill-edit"
```
**2. Để Claude tự cài phần còn lại.** Mở Claude Code, kéo file [`CAI-DAT.md`](CAI-DAT.md) vào và gõ:
> Cài Skill Edit theo file này.

Claude sẽ kiểm tra máy, cài các công cụ cần thiết, hỏi phong cách bạn muốn, cho xem trước, rồi dựng thử một clip mẫu.

## Sử dụng
```bash
cd ~/Movies/SkillEdit && claude
```
> Dùng Skill Edit dựng clip từ file `~/Desktop/review.mp4`, khung 9:16.

> Đổi phong cách, edit giống clip này: `~/Downloads/mau.mp4`.

Xem hướng dẫn chi tiết tại [`HUONG-DAN.md`](HUONG-DAN.md).

## Yêu cầu
- macOS (Apple Silicon) hoặc Windows 10/11 (khuyến nghị GPU NVIDIA)
- Claude Code với tài khoản Claude Pro/Max hoặc API key
- Khoảng 5 GB dung lượng trống

## Giấy phép tài nguyên
Nhạc nền dùng thư viện Mixkit (Mixkit Free License). Phông chữ dùng font có sẵn trên máy, skill không phân phối font.
