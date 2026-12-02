# Skill Edit — quy trình & luật

**Kiểu dáng (font, màu, cỡ, vị trí phụ đề, hiệu ứng chữ, màu hình, nhịp, nhạc) lấy từ `style.json` của người dùng.** File này chỉ là quy trình kỹ thuật và luật chung; chỗ nào style nói khác thì theo style.

`<python>` = `.venv/bin/python` (Mac) hoặc `.venv\Scripts\python` (Windows). Đường dẫn `scripts/…` tính từ thư mục làm việc.

## 1. Soát nguồn
- `<python> scripts/qc.py <file>`: xem độ phân giải, fps, thời lượng, khoảng lặng, LUFS.
- `<python> scripts/contact_sheet.py <out.jpg> <file> 1 6`: contact sheet 1 fps, **xem ảnh**. Ghi danh mục tư liệu vào `brief.md`
  (file, nội dung, mốc dùng được, lỗi).
- Clip AI có lỗi (tay/ngón sai, chữ méo, logo biến dạng) → cắt hình, giữ tiếng, phủ ảnh/b-roll khớp lời. Báo người dùng mốc lỗi.
- Clip điện thoại quay dọc có metadata xoay → `e365.probe` trả w/h đã xoay sẵn.

## 2. Transcript
- `<python> scripts/transcribe.py <video> projects/X/work/words.json` (truyền cả thư mục cũng được).
- **Hiệu đính tay** tên riêng, đơn vị (W, K, lm…), thuật ngữ. Ghi bảng sửa vào `work/fix.tsv` (`sai<TAB>đúng`).
- Câu nghi ngờ → cắt riêng đoạn đó (`ffmpeg -ss -t`) rồi nhận giọng lại để so.
- Nhiều take cùng một câu → chọn **1 take**, không ghép hai take.
- Whisper hay nhận clip không lời thành câu ảo ("Hãy subscribe cho kênh…") → bỏ qua.

## 3. Mạch dựng
Theo lời nói và style. Nếu style không nói gì: mở đầu thấy người nói → vấn đề → giải pháp → lý do → bằng chứng → lợi ích → CTA nếu kênh cần.

## 4. Hình & chữ
- Chuyển cảnh theo `hinh.chuyen_canh` (mặc định cắt thẳng). Chèn ảnh/b-roll khi lời nhắc tới, nhịp theo `nhip.chen_moi_giay`.
- Ảnh tĩnh zoom chậm (`z=(1.0, 1.08)`) nếu `hinh.zoom_cham`. Clip AI 720p giữ nguyên khung, không zoom (lộ vỡ hình).
- **Chữ không đè mặt, logo, sản phẩm.** Clip 9:16 đăng TikTok: chữ nằm trong vùng x 120–960, y 240–1260 (khung 1080x1920); dưới y 840 không vượt x 900.
- Phụ đề: tối đa 2 dòng, mỗi dòng ≤ 1 keyword, hiện ≥ 0,9 s, ≤ 20 ký tự/giây. Vị trí, cỡ, màu, nền hộp theo `style.json` → `phu_de`.
- Chữ động lớn (`kin`): nhiều/ít theo `chu_dong.muc_do`; hiệu ứng `fade` / `pop` / `truot` / `troi` / `khong`; đứng ≥ `dung_toi_thieu` giây rồi mới ra. Có chữ động thì phụ đề tự ẩn.
- Font chỉ lấy trong máy (`scripts/fonts.py`), phải gõ được tiếng Việt. Chữ in hoa cỡ lớn: soát dấu chồng (Ổ, Ể, Ẩ) không bị cắt.

## 5. Âm thanh (đã đóng gói trong `e365`)
Cắt lặng > 0,4 s, fade 12/15 ms mỗi mối cắt, highpass 90 Hz, nén nhẹ, nhạc duck theo giọng, chuẩn **-14 LUFS, true peak -1,5 dB**.
Nhạc người dùng bỏ vào `assets/music` được ưu tiên. Không có thì `MUSIC="auto"` chọn bộ Mixkit đã tải, theo mood `auto:tech|drive|groove|warm`.

## 6. Ghép & xuất
- fps ra = **đúng fps nguồn** (25 giữ 25, không đổi sang 30 vì lặp frame, hình giật).
- Nháp 720p (encode GPU), bản giao `FINAL=1` 1080p libx264. Mỗi lần sửa tăng `VER`, không ghi đè.
- Tên file ngắn: `<NAME>_<16x9|9x16>_v<n>.mp4`.

## 7. Tự kiểm trước khi giao
Contact sheet bản cuối (mỗi cảnh ≥ 1 khung): không chữ đè mặt/sản phẩm, không frame lỗi.
`<python> scripts/qc.py <file>` phải ra -14 LUFS, TP ≤ -1,5, tiếng dài bằng hình.

## 8. Máy
- Giải mã GPU tự chọn: Mac videotoolbox, Windows NVIDIA NVDEC, không có GPU thì dùng CPU. Ép bằng `E365_HW=vt|cuda|none`.
- Clip Sony XAVC tự chuyển giải mã CPU (chậm hơn, bình thường).

## 9. Luật nội dung
- Không bịa thông số. Chỉ dùng số có trong lời nói hoặc tài liệu người dùng gửi.
- Chỉ dùng nhạc/SFX có giấy phép. Clip của kênh khác chỉ để tham khảo style.
- Tránh từ sáo rỗng: đẳng cấp vượt trội, siêu phẩm, bứt phá…
