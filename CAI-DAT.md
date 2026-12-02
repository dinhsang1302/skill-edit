# CÀI ĐẶT TỰ ĐỘNG — Skill Edit

> **Cách dùng:** mở Claude Code, kéo file này vào (hoặc dán đường dẫn) rồi gõ:
> **"Cài Skill Edit theo file này cho anh."**
> Claude đọc file, tự cài từng phần, **hỏi anh muốn edit theo style nào** (anh mô tả bằng lời hoặc ném clip mẫu), rồi chạy thử ra 1 clip theo đúng style đó.
> Anh chỉ phải làm tay ở chỗ ghi **[ANH TỰ LÀM]**.

Skill Edit **không kèm sẵn style hay font nào**. Chữ dùng font có sẵn trong máy. Phong cách là do anh mô tả hoặc học từ clip mẫu.

---

## Dành cho Claude: làm đúng thứ tự, mỗi bước báo người dùng 1 dòng

### Bước 1 — Nhận máy
- Chạy `uname -s`. `Darwin` là Mac. `MINGW`/`MSYS`/`CYGWIN` hoặc lệnh lỗi là Windows (Claude Code trên Windows chạy Bash qua Git Bash).
- Mac: chạy `uname -m`. Ra `x86_64` (Mac Intel) → báo: "máy Intel không chạy được nhận giọng mlx; vẫn dựng được nếu anh gửi sẵn lời thoại". Vẫn cài tiếp.
- `$SK` = thư mục chứa file này. `$WS` = thư mục làm việc: Mac `~/Movies/SkillEdit`, Windows `%USERPROFILE%\Videos\SkillEdit`.
  Người dùng muốn để chỗ khác thì dùng chỗ đó.

### Bước 2 — Đặt skill vào đúng chỗ
Claude Code chỉ tự nhận skill nằm trong `~/.claude/skills/`:
- Chưa có `~/.claude/skills/skill-edit/SKILL.md` → chép cả thư mục `$SK` vào `~/.claude/skills/skill-edit/`
  (Mac: `rsync -a "$SK/" ~/.claude/skills/skill-edit/`; Windows: `Copy-Item -Recurse`). Từ đây `$SK` = `~/.claude/skills/skill-edit`.

### Bước 3 — Phần mềm nền (kiểm từng món, thiếu món nào cài món đó)
| Món | Kiểm | Mac | Windows |
|---|---|---|---|
| Trình cài gói | `brew --version` / `winget --version` | Thiếu Homebrew → **[ANH TỰ LÀM]** vì cần mật khẩu máy: đưa lệnh `! /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`, chờ xong rồi làm tiếp | Thiếu winget → **[ANH TỰ LÀM]**: cài "App Installer" từ Microsoft Store |
| ffmpeg | `ffmpeg -version` | `brew install ffmpeg` | `winget install --id Gyan.FFmpeg -e` |
| Python 3.12 | Mac `brew list python@3.12` · Win `py -3.12 --version` | `brew install python@3.12` | `winget install --id Python.Python.3.12 -e` |
| Git (chỉ Windows) | `git --version` | — | `winget install --id Git.Git -e` |

Windows: winget vừa cài xong thì phiên hiện tại chưa nhận PATH mới → chạy setup ở Bước 4 **lần 2** (setup tự nạp lại PATH).
Vẫn chưa nhận thì báo người dùng mở lại Claude Code.

### Bước 4 — Chạy setup (tạo thư mục làm việc + môi trường Python + nhạc)
Báo trước: "sẽ cài thư viện Python và tải nhạc nền, ~3–5 phút". Sau đó chạy luôn, không hỏi từng món:
- Mac: `bash "$SK/setup.sh" "$WS"` (timeout 10 phút)
- Windows: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$SK/setup.ps1" -WS "$WS"`

Setup tự làm các việc sau (chạy lại an toàn):
1. Tạo `$WS/` gồm `scripts/`, `assets/music/`, `projects/` và `CLAUDE.md`. Không chép font: chữ dùng font có sẵn của máy.
2. Tạo `$WS/.venv` rồi cài thư viện Python:
   - Mac: `numpy scipy pillow mlx-whisper`
   - Windows: `numpy scipy pillow faster-whisper`. Máy có GPU NVIDIA cài thêm `nvidia-cublas-cu12 nvidia-cudnn-cu12==9.*`.
3. Tải 4 bài nhạc Mixkit (Mixkit Free License: dùng online/quảng cáo online được, không dùng cho TV/radio).
4. Chạy `scripts/check_env.py`.

### Bước 5 — Kiểm tra tới khi đạt
`cd "$WS" && <python> scripts/check_env.py`, với `<python>` = `.venv/bin/python` (Mac) hoặc `.venv\Scripts\python` (Windows).
Phải in **"KẾT QUẢ: đủ để dựng."**. Còn dòng `THIẾU` thì sửa theo bảng dưới rồi chạy lại.
Cùng một lỗi lặp lại 2 lần → dừng, báo người dùng nguyên văn dòng lỗi và việc họ cần làm.
Dòng `(tuỳ) chưa có style.json` lúc này là bình thường, sẽ xử lý ở Bước 6.

| Dòng THIẾU | Sửa |
|---|---|
| `ffmpeg` | cài lại theo Bước 3, mở terminal mới |
| `numpy` / `scipy` / `PIL` | `<python> -m pip install numpy scipy pillow` |
| `mlx_whisper` | `<python> -m pip install mlx-whisper` (chỉ Mac Apple Silicon) |
| `faster_whisper` | `<python> -m pip install faster-whisper` |
| `nhạc nền` | `<python> scripts/music.py --install` (cần mạng) |
| `font …` | font ghi trong style.json không có trong máy hoặc thiếu dấu tiếng Việt → `<python> scripts/fonts.py <từ khoá>` tìm font thay, sửa `style.json` |
| `e365 selftest` | đọc dòng lỗi in kèm; thường là thiếu thư viện ở các dòng trên |

Dòng `(tuỳ)` không phải lỗi. Ví dụ không có GPU thì vẫn dựng bằng CPU, chỉ chậm hơn. Muốn ép chạy CPU thì đặt `E365_HW=none`.

### Bước 6 — HỎI STYLE người dùng → viết `$WS/style.json` (bắt buộc, đừng bỏ qua)
Hỏi **một lần**, gộp gọn:
> "Anh muốn clip edit theo kiểu nào? Anh có thể:
> (1) **mô tả bằng lời**: kênh đăng, khung dọc/ngang, chữ to hay ít chữ, màu chủ đạo, phụ đề kiểu gì, nhịp nhanh/chậm, nhạc vui/sang/trầm…
> (2) **ném 1–3 clip mẫu** muốn làm giống (đường dẫn file)
> (3) **gửi đoạn chữ/caption mẫu** (vd. cách viết hoa, emoji, keyword nhấn)
> Hoặc trả lời 'mặc định' để dùng kiểu trung tính: chữ trắng viền đen, ít hiệu ứng."

**(1) Mô tả bằng lời** → quy ra từng mục của `style.json` (bảng dưới). Chỗ nào người dùng không nói thì chọn theo bối cảnh và nói ra lựa chọn đó.

**(2) Clip mẫu** → với mỗi clip:
`<python> scripts/style_ref.py <clip>`. Lệnh này in `report.json` (khung, fps, số cảnh, độ dài cảnh trung bình, nhịp cắt/phút, độ sáng/ấm-lạnh, khoảng lặng)
và 3 ảnh trong `style_ref/<tên>/`. **Xem cả 3 ảnh**, rồi rút ra:
- **Chữ:** đậm hay mảnh, có chân (serif) hay không, viết hoa không, màu chữ và màu nhấn, có viền hay bóng, có nền hộp sau phụ đề không, cỡ chữ so với khung, vị trí (trên/giữa/dưới).
  Đoán font gần giống rồi tìm font có sẵn: `<python> scripts/fonts.py <từ khoá>`. Thêm `--sheet style_ref/fonts.png` để ra ảnh so mặt chữ, chọn font gần nhất **trong máy**. Không tải font mới.
- **Hiệu ứng chữ:** mờ dần (`fade`), nảy (`pop`), trượt ngang (`truot`), trồi lên (`troi`) hay hiện thẳng (`khong`). Thời gian vào/ra ước theo khung hình.
- **Nhịp:** cảnh trung bình bao nhiêu giây → `nhip.chen_moi_giay`. Cắt lặng gắt hay thoáng → `nhip.cat_lang` (0,2–0,6 s).
- **Màu hình:** theo `goi_y_mau` → `hinh.mau`.
- **Nhạc:** mood gần nhất trong `auto:tech|drive|groove|warm`.
- Cần biết họ nói nhanh hay chậm thì nhận giọng clip mẫu: `<python> scripts/transcribe.py <clip> style_ref/<tên>/words.json`.

Clip mẫu **chỉ để học style**. Không đưa hình/tiếng của nó vào bản dựng.

**(3) Chữ mẫu** → lấy cách viết hoa, độ dài dòng, cách chọn keyword, ghi vào `ghi_chu`.

**Viết `$WS/style.json`** (cấu trúc mẫu: `$SK/style.example.json`). Ý nghĩa từng mục:
| Mục | Ý nghĩa | Giá trị |
|---|---|---|
| `ten`, `mo_ta`, `nguon` | tên style, mô tả 1–2 câu, nguồn (lời / tên clip mẫu) | chữ |
| `khung` | khung mặc định | `"16x9"` · `"9x16"` |
| `chu.font_chinh` / `font_nhan` / `font_phu` | font chữ chính / chữ nhấn (keyword) / chữ phụ (từ nối, chú thích) | danh sách tên font trong máy, thử lần lượt |
| `chu.mau`, `mau_nhan`, `mau_phu`, `vien`, `do_day_vien`, `bong`, `viet_hoa` | màu (hex), viền (hex hoặc `null`), độ dày viền px, bóng đổ, viết hoa chữ chính/nhấn | |
| `phu_de.bat` | có phụ đề không | `true` / `false` |
| `phu_de.font`, `co_ngang`, `co_doc`, `y_ngang`, `y_doc` | font, cỡ chữ (khung 1080), vị trí theo tỉ lệ chiều cao | vd. 60, 52, 0.86, 0.66 |
| `phu_de.mau`, `mau_keyword`, `vien`, `nen`, `viet_hoa` | màu chữ, màu keyword, viền; `nen` = hộp nền `"#RRGGBBAA"` hoặc `null` | |
| `chu_dong.bat`, `hieu_ung`, `vao`, `ra`, `dung_toi_thieu`, `muc_do` | chữ động lớn: bật/tắt, kiểu hiện, giây vào/ra, giây đứng tối thiểu, dùng `it` / `vua` / `nhieu` | `fade` `pop` `truot` `troi` `khong` |
| `hinh.mau` | màu hình | `trung_tinh` `am` `lanh` `toi` `sang` `trang_den` `goc` hoặc chuỗi filter ffmpeg |
| `hinh.zoom_cham`, `hinh.chuyen_canh` | zoom chậm ảnh/cảnh tĩnh; chuyển cảnh | `true`/`false`; `cat_thang` / `hoa_tan` |
| `nhip.cat_lang`, `nhip.chen_moi_giay` | cắt khoảng lặng dài hơn bao nhiêu giây; bao lâu đổi một hình chèn | vd. 0.4, 3 |
| `nhac` | nhạc nền | `"auto"`, `"auto:groove"`, đường dẫn file, `null` |
| `ghi_chu` | luật riêng của style (cách chọn keyword, emoji, điều không làm…) | chữ |

Rồi **cho người dùng duyệt**:
`<python> scripts/style_preview.py [<clip của họ hoặc clip mẫu> <giây>]` → `style_preview/preview.png` (khung 16:9 + 9:16) và `preview.mp4` (3 s xem hiệu ứng chữ).
**Xem ảnh**, mở cho người dùng xem (Mac `open`, Windows `start`), hỏi "đúng ý chưa". Họ góp ý → sửa `style.json` → chạy lại preview tới khi ưng.
Muốn giữ nhiều style: lưu thêm `styles/<ten>.json`, khi dựng chép vào `style.json` hoặc đặt `E365_STYLE=styles/<ten>.json`.

### Bước 7 — Chạy thử ra clip theo style đã chốt
`cd "$WS" && <python> scripts/check_env.py` (lúc này phải có `OK style.json`), rồi `<python> scripts/demo_project.py`.
Mất 1–3 phút; lần đầu tải thêm model nhận giọng ~1,6 GB, báo trước cho người dùng.
Ra dòng `XONG … máy SẴN SÀNG` là cài xong. Mở thư mục chọn sẵn file clip mẫu: Mac `open -R <file>`, Windows `explorer.exe /select,"<file>"`.

### Bước 8 — Báo người dùng (3 dòng)
- Đã cài xong, thư mục làm việc ở `$WS`, style đã lưu: `<tên style>`.
- Dựng clip: `cd "$WS" && claude`, rồi gõ *"Dùng Skill Edit dựng clip từ file <đường dẫn>"*.
- Đổi style bất cứ lúc nào: *"đổi style, đây là clip mẫu mới …"*. Hướng dẫn đầy đủ: `$SK/HUONG-DAN.md`.

---

## Tóm tắt những gì được cài
| Thứ | Để làm gì | Dung lượng |
|---|---|---|
| ffmpeg | đọc, ghép, xuất video và âm thanh | ~100 MB |
| Python 3.12 + numpy, scipy, pillow | vẽ chữ/phụ đề, xử lý tiếng | ~250 MB |
| mlx-whisper (Mac) / faster-whisper (Windows) + model large-v3-turbo | nhận giọng tiếng Việt ra transcript | ~1,6 GB |
| 4 bài nhạc Mixkit | nhạc nền có giấy phép | ~20 MB |

**Không cài:** font (dùng font có sẵn của máy), style dựng sẵn, Codex CLI, lọc tạp âm, chống rung, che biển số, CapCut, canh trần CPU.
