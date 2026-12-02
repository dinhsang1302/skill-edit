---
name: skill-edit
description: Skill Edit — dựng clip video có người nói (review, giới thiệu sản phẩm, hướng dẫn, vlog) ra MP4 theo STYLE RIÊNG của người dùng (mô tả bằng lời hoặc học từ clip mẫu họ đưa, lưu ở style.json). Gồm cắt theo lời, bỏ khoảng lặng, phụ đề tiếng Việt có keyword màu, chữ động, nhạc nền có giấy phép duck theo giọng, chuẩn âm -14 LUFS. Không kèm font hay style dựng sẵn — dùng font có sẵn trong máy. Tự kiểm tra máy và tự cài thứ còn thiếu (theo CAI-DAT.md). Dùng khi người dùng nói "Skill Edit", "skill edit", "dựng clip", "edit video", "edit giống clip này", "đổi style edit", hoặc đưa file video và nhờ cắt + thêm phụ đề + chữ + nhạc. Chạy trên macOS (Apple Silicon) và Windows; khung 16:9 hoặc 9:16.
---

# Skill Edit

Dựng clip người nói: **cắt gọn theo lời → phụ đề → chữ nhấn → nhạc → MP4**, theo **style của người dùng** trong `style.json`.
Skill không có style hay font dựng sẵn. Trả lời người dùng bằng tiếng Việt, ngắn, kết luận trước.

`$SK` = thư mục skill này (thường `~/.claude/skills/skill-edit`). `$WS` = thư mục làm việc: Mac `~/Movies/SkillEdit`, Windows `%USERPROFILE%\Videos\SkillEdit`.
Nếu Claude Code đang mở trong thư mục có `scripts/e365.py` và `.venv` thì `$WS` là thư mục đó.
`<python>` = `$WS/.venv/bin/python` (Mac) hoặc `$WS/.venv/Scripts/python.exe` (Windows).

## Bước 0 — Máy và style sẵn sàng chưa (mỗi phiên kiểm 1 lần)
Máy đạt khi có đủ 4 điều kiện:
- `$WS/.venv` và `$WS/scripts/e365.py` đều có;
- `$WS/.skill_version` trùng `$SK/VERSION`;
- `<python> $WS/scripts/check_env.py` in "KẾT QUẢ: đủ để dựng.";
- `$WS/style.json` đã có.

Thiếu máy → **làm theo `$SK/CAI-DAT.md`** (tự cài, chỉ dừng ở chỗ ghi [ANH TỰ LÀM]).
Thiếu `style.json` → làm **Bước 6 của CAI-DAT.md**: hỏi style bằng lời / clip mẫu / chữ mẫu → viết `style.json` → preview → người dùng duyệt.

## Đổi / thêm style
Người dùng nói "đổi style", "edit giống clip này", hoặc gửi clip mẫu mới → làm lại Bước 6 của CAI-DAT.md.
Trước khi ghi đè, lưu style cũ sang `styles/<ten-cu>.json`. Dựng 1 clip theo style khác: chép `styles/<ten>.json` vào `style.json` hoặc đặt `E365_STYLE=styles/<ten>.json`.
Style chỉ áp cho 1 dự án → để `style.json` trong thư mục dự án và đặt `E365_STYLE` khi chạy build.

## Bước 1 — Nhận việc
- Tạo dự án: `<python> scripts/new_project.py <Ten> --no-open`. Tên ngắn, không dấu.
  **Chép** (không di chuyển) clip vào `input/`, ảnh/b-roll vào `insert/`.
- Hỏi gộp 1 lần những gì chưa rõ. Cái nào có mặc định thì tự chọn và nói ra. Mặc định: khung theo `style.json` (không có thì theo nguồn), fps theo nguồn.
- Điền `brief.md`, ghi style đang dùng.

## Bước 2 — Dựng (đọc `references/quy-trinh.md` và `$WS/style.json` trước)
1. **Soát nguồn**: `<python> scripts/qc.py <file>`, rồi `<python> scripts/contact_sheet.py <dự án>/work/sheet.jpg <file> 1 6` và **xem ảnh**.
2. **Transcript**: `<python> scripts/transcribe.py <file> <dự án>/work/words.json`. Hiệu đính tay tên riêng, đơn vị, thuật ngữ.
   Từ nào không chắc thì hỏi người dùng. Bảng sửa từ để ở `work/fix.tsv` (`sai<TAB>đúng`).
3. **Gợi ý phụ đề** (khi `phu_de.bat`): `<python> scripts/words_to_caps.py <dự án>/work/words.json --fix <dự án>/work/fix.tsv`
   (9:16 tối đa ~42 ký tự/dòng, 16:9 ~46). Đọc lại, chọn keyword theo `ghi_chu` của style, rồi dán vào `caps`.
4. **Viết `work/build.py`** (new_project đã chép sẵn từ `scripts/build_template.py`; build tự đọc `style.json` cho font, màu, phụ đề, hiệu ứng chữ, màu hình, nhạc). Điền `NAME`, `FPS` và `SEGS`:
   - `keep`: các khúc giây nguồn giữ lại. Cắt khoảng lặng dài hơn `nhip.cat_lang`, bỏ câu nói hỏng.
   - `shots`: hình của đoạn. Cảnh người nói dùng cùng file và cùng giây nguồn với tiếng để khớp môi.
     Ảnh/b-roll trong `insert/` chèn khi lời nhắc tới, khoảng `nhip.chen_moi_giay` giây đổi 1 lần. Ảnh tĩnh zoom chậm `z=(1.0, 1.08)` nếu `hinh.zoom_cham`.
   - `caps`: phụ đề, mỗi dòng tối đa 1 keyword.
   - `kin`: chữ động theo `chu_dong.muc_do` (`it`: chỉ số liệu/tên sản phẩm · `vua`: vài cụm mỗi đoạn · `nhieu`: hầu hết câu).
     Vai chữ: `w` chính, `k` nhấn, `it` phụ. Phụ đề tự ẩn khi chữ động hiện.
5. **Nháp**: `cd "$WS" && <python> projects/X/work/build.py` → `output/<NAME>_<ratio>_v<n>_nhap.mp4` (720p).
   Build tự soát chữ tràn khung, chữ đè phụ đề, chữ không đủ thời gian đứng. Lỗi thì sửa vị trí/cỡ/mốc rồi chạy lại.
   Muốn xem nhanh 1 đoạn: `build.py 03`.
6. **Tự kiểm**: contact sheet bản nháp (**xem ảnh**: chữ không đè mặt/sản phẩm, đúng style đã duyệt) và `<python> scripts/qc.py <bản nháp>`
   (phải ra -14 LUFS, tiếng dài bằng hình). Gửi người dùng xem.
7. **Bản giao**: `FINAL=1 VER=n <python> projects/X/work/build.py` (1080p, libx264).

## Bước 3 — Giao
- Mở thư mục chọn sẵn file: Mac `open -R <file>`, Windows `explorer.exe /select,"<file>"`.
- Báo 3 dòng: mạch dựng, chỗ đã cắt, nhạc đang dùng (tên bài + giấy phép), từ cần người dùng soát.
- Người dùng góp ý → sửa `build.py`, tăng `VER`, render lại. **Không ghi đè bản cũ.**
  Góp ý về *kiểu* (font, màu, hiệu ứng) áp cho mọi clip sau → sửa `style.json` (và báo là đã sửa style), không chỉ sửa build.

## Luật
- Không bịa thông số. Chỉ đưa lên màn hình số liệu có trong lời nói hoặc tài liệu người dùng gửi.
- Chỉ dùng nhạc/SFX có giấy phép rõ ràng. Clip mẫu của kênh khác chỉ để học style, không đưa hình/tiếng vào bản dựng.
- Font chỉ lấy trong máy (`scripts/fonts.py`), phải gõ được tiếng Việt. Không tự tải font.
- Người dùng cần tính năng ngoài Skill Edit (lọc tạp âm, chống rung, che biển số, CapCut, vẽ ảnh AI) → báo là Skill Edit chưa có.

## Code
| File | Vai trò |
|---|---|
| `CAI-DAT.md` | Hướng dẫn cài + hỏi style, để Claude tự làm từng bước |
| `style.example.json` | Cấu trúc mẫu của `style.json` |
| `setup.sh` / `setup.ps1` | Cài và tạo `$WS` (Mac / Windows), chạy lại an toàn |
| `scripts/check_env.py` | Kiểm tra máy + font của style, thoát mã 1 nếu còn THIẾU |
| `scripts/style_ref.py` | Phân tích clip mẫu: nhịp cắt, màu, khung + ảnh để soi chữ |
| `scripts/fonts.py` | Liệt kê font có sẵn gõ được tiếng Việt, `--sheet` ra ảnh so mặt chữ |
| `scripts/style_preview.py` | Ảnh + clip 3 s xem trước style để người dùng duyệt |
| `scripts/demo_project.py` | Chạy thử trọn quy trình ra 1 clip mẫu |
| `scripts/e365.py` | Thư viện: `STYLE` (đọc style.json), `find_font`/`vn_ok`, `VReader`, `Encoder`, `Word`/`layout_line` (chữ động 5 hiệu ứng), `cap_img` (phụ đề, có nền hộp), `check_layout`, `cut_voice`/`final_mix`/`mux`/`loudness` |
| `scripts/build_template.py` | Mẫu build 1 dự án: SEGS → render có cache → âm thanh → MP4 |
| `scripts/transcribe.py`, `words_to_caps.py` | Nhận giọng tiếng Việt từng từ, gợi ý dòng phụ đề |
| `scripts/music.py` | Tải và chọn nhạc Mixkit có giấy phép |
| `scripts/qc.py`, `contact_sheet.py`, `new_project.py` | Soát thông số/LUFS/khoảng lặng, contact sheet, tạo khung dự án |
