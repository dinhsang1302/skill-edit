# Xưởng dựng clip — Skill Edit

Dựng mọi clip trong thư mục này theo **Skill Edit** (`skill-edit`): đọc `{{SK}}/SKILL.md`, `{{SK}}/references/quy-trinh.md` và **`style.json`** (style của người dùng) trước khi dựng.

- Trả lời tiếng Việt, ngắn, kết luận trước.
- Python: `{{PY}}`. Mỗi clip một thư mục `projects/<YYYY-MM-DD>_<Ten>/` (tạo bằng `{{PY}} scripts/new_project.py <Ten>`).
- Chưa có `style.json` hoặc người dùng muốn đổi style → hỏi style (mô tả / clip mẫu / chữ mẫu) theo `{{SK}}/CAI-DAT.md` bước 6, preview cho duyệt.
- Script là nguồn của bản dựng (`projects/X/work/build.py`); mỗi lần sửa tăng `VER`, không ghi đè bản cũ.
- Font chỉ dùng font có sẵn trong máy, gõ được tiếng Việt. Không bịa thông số; chỉ dùng nhạc có giấy phép.
- Xong bản nào thì mở thư mục chọn sẵn file đó ({{REVEAL}}).
