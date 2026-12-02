# Skill Edit

Skill cho Claude Code dựng clip có người nói ra MP4 **theo style riêng của bạn**: cắt gọn theo lời, phụ đề tiếng Việt, chữ động, nhạc nền có giấy phép, chuẩn âm -14 LUFS.
Không kèm font hay style dựng sẵn. Lúc cài, Claude hỏi bạn muốn edit kiểu gì: mô tả bằng lời, gửi chữ mẫu, hoặc ném clip mẫu để Claude học theo.
Chạy trên Mac (Apple Silicon) và Windows; khung 16:9 hoặc 9:16.

## Cài
```bash
git clone https://github.com/dinhsang1302/skill-edit ~/.claude/skills/skill-edit
```
```powershell
git clone https://github.com/dinhsang1302/skill-edit "$env:USERPROFILE\.claude\skills\skill-edit"
```
Rồi mở Claude Code, kéo file [`CAI-DAT.md`](CAI-DAT.md) vào và gõ: **"Cài Skill Edit theo file này cho anh."**
Claude tự cài ffmpeg, Python, thư viện, model nhận giọng, nhạc nền → hỏi style → cho xem trước → chạy thử ra 1 clip.

## Dựng clip
```
cd ~/Movies/SkillEdit && claude          # Windows: cd "$env:USERPROFILE\Videos\SkillEdit"; claude
```
> Dùng Skill Edit dựng clip từ file `<đường dẫn>`.
> Đổi style: *"đổi style, edit giống clip này: `<đường dẫn clip mẫu>`"*.

Hướng dẫn đầy đủ: [`HUONG-DAN.md`](HUONG-DAN.md).

## Nội dung gói
- `CAI-DAT.md`: cài + hỏi style để Claude tự làm · `HUONG-DAN.md`: hướng dẫn dùng · `SKILL.md`: điểm vào của skill
- `style.example.json`: cấu trúc file style · `setup.sh` (Mac), `setup.ps1` (Windows) · `references/quy-trinh.md`
- `scripts/`: `e365.py` (thư viện), `build_template.py`, `style_ref.py` (phân tích clip mẫu), `fonts.py` (font có sẵn trong máy), `style_preview.py`, `transcribe.py`, `words_to_caps.py`, `music.py`, `qc.py`, `contact_sheet.py`, `new_project.py`, `check_env.py`, `demo_project.py`

Không có: font kèm theo, style dựng sẵn, Codex vẽ ảnh, lọc tạp âm, chống rung, che biển số, CapCut, canh trần CPU.
