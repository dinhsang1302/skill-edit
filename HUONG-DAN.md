# Hướng dẫn dùng Skill Edit

Mục tiêu: bỏ clip vào thư mục, gõ yêu cầu cho Claude Code, nhận về file `.mp4` đã cắt gọn, có phụ đề, chữ và nhạc **theo style của bạn**.
Skill không kèm font hay style dựng sẵn: chữ dùng font có sẵn trong máy, phong cách lấy từ mô tả hoặc clip mẫu bạn đưa (lưu ở `style.json`).

## 1. Cài đặt
### Cách nhanh (khuyên dùng)
1. Cài **Claude Code** (bước 1b bên dưới nếu chưa có).
2. Mở Claude Code, kéo file **`CAI-DAT.md`** vào khung chat và gõ:
   > Cài Skill Edit theo file này cho anh.
3. Claude tự kiểm tra máy, cài phần thiếu, rồi **hỏi style** (xem mục 2), cho xem ảnh và clip 3 s xem trước, cuối cùng chạy thử ra 1 clip theo style đó. Claude chỉ dừng hỏi khi máy Mac chưa có Homebrew (cần mật khẩu máy).
   Lúc đó Claude đưa lệnh, anh gõ `!` + lệnh đó vào khung chat để tự chạy.

### 1b. Cài Claude Code (nếu chưa có)
**Mac** (Terminal):
```bash
curl -fsSL https://claude.ai/install.sh | bash
claude                       # lần đầu: đăng nhập
```
**Windows** (PowerShell):
```powershell
winget install Git.Git       # Claude Code trên Windows cần Git for Windows
irm https://claude.ai/install.ps1 | iex
claude
```
Lệnh cài có thể đổi theo thời gian, xem bản mới nhất ở docs.claude.com (Claude Code → Setup).

### Cài tay (khi không muốn để Claude cài)
```bash
# Mac
bash <thư mục skill>/setup.sh                  # tạo ~/Movies/SkillEdit
cd ~/Movies/SkillEdit && .venv/bin/python scripts/demo_project.py
```
```powershell
# Windows
powershell -ExecutionPolicy Bypass -File <thư mục skill>\setup.ps1      # tạo %USERPROFILE%\Videos\SkillEdit
cd "$env:USERPROFILE\Videos\SkillEdit"; .\.venv\Scripts\python scripts\demo_project.py
```
Muốn Claude tự nhận skill ở mọi thư mục: chép thư mục skill vào `~/.claude/skills/skill-edit/`.

### Cần có
| Thứ | Mac | Windows |
|---|---|---|
| Máy | Apple Silicon (M1 trở lên) | Windows 10/11 64-bit; có GPU NVIDIA thì nhanh hơn, không có vẫn chạy |
| Trống ổ đĩa | ≥ 5 GB | ≥ 6 GB |
| Tài khoản | Claude Pro/Max hoặc API key | như Mac |
| Tự cài bởi setup | ffmpeg, Python 3.12, numpy/scipy/pillow, mlx-whisper, nhạc Mixkit | ffmpeg (Gyan), Python 3.12, Git, faster-whisper, nhạc Mixkit |
| Font | không cài: dùng font có sẵn của máy (Arial, Georgia, Verdana… hoặc font bạn đã cài) | như Mac (Arial, Segoe UI, Tahoma…) |

## 2. Chọn style (lúc cài, hoặc bất cứ lúc nào muốn đổi)
Claude hỏi anh muốn edit kiểu nào. Có 3 cách trả lời, kết hợp được:
- **Mô tả bằng lời**, ví dụ: *"TikTok dọc, chữ to đậm viết hoa, keyword vàng, phụ đề có hộp đen mờ, chữ nảy lên, nhịp nhanh, nhạc sôi động"*.
- **Ném clip mẫu**: *"edit giống clip này: ~/Downloads/mau.mp4"*. Claude đo nhịp cắt, màu hình, xem khung hình để đoán kiểu chữ, rồi chọn font gần giống nhất **trong máy**.
- **Gửi chữ mẫu**: caption/tiêu đề mẫu để Claude học cách viết hoa, chọn keyword.

Claude ghi kết quả vào `style.json`, render `style_preview/preview.png` + `preview.mp4` cho anh duyệt. Anh góp ý ("chữ nhỏ lại", "đổi màu nhấn sang đỏ") thì Claude sửa tới khi ưng.
Đổi style sau này: *"đổi style, đây là clip mẫu mới …"*. Style cũ được lưu ở `styles/` để dùng lại.

## 3. Dựng một clip
1. Mở Claude Code tại thư mục làm việc: Mac `cd ~/Movies/SkillEdit && claude`, Windows `cd "$env:USERPROFILE\Videos\SkillEdit"; claude`.
2. Gõ yêu cầu, ví dụ:
   > Dùng Skill Edit dựng clip từ file `~/Desktop/review.mp4`, khung 9:16, ~45 s, đăng TikTok. Ảnh sản phẩm ở `~/Desktop/anh/`.

   Có kịch bản thì dán kèm, chữ trên màn hình sẽ bám nguyên văn kịch bản.
3. Claude làm lần lượt: tạo dự án `projects/<ngày>_<Ten>/` và chép file vào → soát nguồn → nhận giọng, hỏi lại từ không chắc
   → viết `work/build.py` (mốc cắt, phụ đề, chữ, nhạc) → render **nháp 720p** → tự kiểm → mở thư mục chỉ sẵn file.
4. Góp ý bằng lời, ví dụ "phụ đề to hơn", "bỏ chữ ở giây 12", "đổi nhạc vui hơn", "cắt câu đầu". Claude sửa script rồi xuất bản mới (`v2`, `v3`…), bản cũ giữ nguyên.
5. Ưng rồi thì gõ **"xuất bản giao"** → file 1080p trong `projects/X/output/`.

### Bỏ file vào đâu (nếu tự kéo)
- `input/`: clip gốc có người nói
- `insert/`: ảnh sản phẩm, b-roll, ảnh minh hoạ
- `assets/music/`: nhạc riêng có giấy phép (không bỏ thì dùng bộ Mixkit có sẵn)
- `brief.md`: sản phẩm, kênh đăng, tỉ lệ khung, số liệu cần nhấn

## 4. Tự chạy tay (không cần Claude)
```bash
.venv/bin/python scripts/fonts.py bold                    # font có sẵn gõ được tiếng Việt
.venv/bin/python scripts/style_ref.py ~/Downloads/mau.mp4   # phân tích clip mẫu
.venv/bin/python scripts/style_preview.py                  # xem trước style.json
.venv/bin/python scripts/new_project.py TenClip            # tạo dự án, mở Finder
.venv/bin/python scripts/transcribe.py projects/X/input/a.mp4 projects/X/work/words.json
.venv/bin/python scripts/words_to_caps.py projects/X/work/words.json
.venv/bin/python projects/X/work/build.py                  # nháp 720p
.venv/bin/python projects/X/work/build.py 03               # chỉ đoạn 03
FINAL=1 VER=2 .venv/bin/python projects/X/work/build.py    # bản giao 1080p v2
.venv/bin/python scripts/qc.py projects/X/output/<file>.mp4
```
Windows thay `.venv/bin/python` bằng `.venv\Scripts\python`; biến môi trường: `$env:FINAL=1; $env:VER=2; …; Remove-Item Env:FINAL,Env:VER`.

## 5. Skill Edit làm được / không làm
| Có | Không có (bản gọn) |
|---|---|
| Style riêng từ mô tả / clip mẫu | Font/style dựng sẵn (không kèm) |
| Cắt theo lời, bỏ khoảng lặng | Vẽ ảnh AI (Codex) |
| Phụ đề tiếng Việt, keyword màu | Lọc tạp âm giọng |
| Chữ động 5 kiểu (mờ, nảy, trượt, trồi, hiện thẳng) | Chống rung, chọn khúc ít rung |
| Chèn ảnh/b-roll, zoom chậm ảnh tĩnh | Che biển số xe |
| Nhạc nền có giấy phép, duck theo giọng | Dò nói lặp/vấp tự động |
| Chuẩn âm -14 LUFS, 16:9 và 9:16 | Đưa vào CapCut theo track, xuất 4K, canh trần CPU |

## 6. Lỗi hay gặp
| Hiện tượng | Cách xử lý |
|---|---|
| Windows: `ffmpeg`/`py`/`git` "not recognized" ngay sau setup | Mở cửa sổ PowerShell mới, chạy lại setup |
| Windows: "running scripts is disabled" | Chạy đúng lệnh có `-ExecutionPolicy Bypass` |
| Mac: `mlx_whisper` không cài được | Máy Intel không chạy mlx; cần Apple Silicon |
| Nhận giọng Windows báo "GPU lỗi → chạy CPU" | `.venv\Scripts\python -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"` |
| Build báo "Soát bố cục lỗi" | Chữ tràn khung hoặc đè phụ đề: nói Claude sửa, hoặc chỉnh `y`/cỡ chữ trong `build.py` |
| Chữ tiếng Việt mất dấu / ra ô vuông | Font trong style.json thiếu dấu: `<python> scripts/fonts.py <từ khoá>` chọn font có chữ `VN`, sửa style.json |
| Muốn font đẹp hơn font máy | Tự cài font (Google Fonts…) vào máy trước, rồi nói Claude dùng font đó |
| Không có nhạc | `<python> scripts/music.py --install` (cần mạng) hoặc bỏ file nhạc vào `assets/music` |
| Chữ tiếng Việt lỗi trong console Windows | Mở PowerShell mới (setup đã đặt `PYTHONUTF8=1`), dùng Windows Terminal |
