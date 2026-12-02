#!/usr/bin/env python3
"""Liệt kê font CÓ SẴN trong máy (không cần tải thêm) và đánh dấu font gõ được tiếng Việt.
Dùng:  <python> scripts/fonts.py                 → mọi font gõ được tiếng Việt
       <python> scripts/fonts.py bold            → lọc theo từ khoá (tên họ / kiểu / tên file)
       <python> scripts/fonts.py --all serif     → kể cả font không có dấu tiếng Việt
       <python> scripts/fonts.py --sheet out.png [từ khoá]   → ảnh mẫu chữ "Ánh sáng rõ hơn" từng font để chọn bằng mắt
Tên in ra (cột "tên") dùng thẳng trong style.json."""
import sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent)); import e365 as E
from PIL import Image, ImageDraw, ImageFont
args = sys.argv[1:]; ALL = "--all" in args; sheet = None
if "--sheet" in args: i = args.index("--sheet"); sheet = args[i + 1]; del args[i:i + 2]
q = " ".join(a for a in args if not a.startswith("--")).lower()
rows, seen = [], set()
for path, name in E.list_fonts():
    if q and q not in name.lower() and q not in Path(path).stem.lower(): continue
    if name in seen: continue
    ok = E.vn_ok(path)
    if ok or ALL: rows.append((name, path, ok)); seen.add(name)
for name, path, ok in rows: print(f"{'VN ' if ok else '-- '} {name:<40} {Path(path).name}")
print(f"\n{len(rows)} font" + ("" if ALL else " gõ được tiếng Việt") + (f" khớp '{q}'" if q else ""))
if sheet and rows:
    rows = rows[:60]; H = 70; img = Image.new("RGB", (1400, H * len(rows) + 20), (24, 24, 26)); d = ImageDraw.Draw(img)
    lab = ImageFont.truetype(E.first_font(["Arial", "Segoe UI"]), 18)
    for k, (name, path, ok) in enumerate(rows):
        y = 10 + k * H; d.text((14, y + 24), name[:34], font=lab, fill=(150, 150, 160))
        try: d.text((420, y + 8), "Ánh sáng RÕ HƠN — Đẹp lắm 123", font=ImageFont.truetype(path, 44), fill=(250, 250, 250))
        except Exception: pass
    img.save(sheet); print("ảnh mẫu:", sheet)
