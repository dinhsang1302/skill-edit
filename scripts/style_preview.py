#!/usr/bin/env python3
"""Xem trước style.json để người dùng duyệt TRƯỚC khi dựng clip thật.
Dùng:  <python> scripts/style_preview.py [video_nền] [giây] [--text "chữ chính|chữ phụ|CHỮ NHẤN"] [--cap "câu phụ đề|keyword"]
Ra:   style_preview/preview.png (khung 16:9 + 9:16: phụ đề + 1 dòng chữ động lúc đã hiện đủ)
      style_preview/preview.mp4 (3 s, thấy hiệu ứng chữ vào → đứng → ra)
Không có video nền → nền xám chuyển màu."""
import sys, os, subprocess
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent)); import e365 as E
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "style_preview"; OUT.mkdir(exist_ok=True)
a = sys.argv[1:]
def opt(k, d):
    if k in a: i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d
txt = opt("--text", "Ánh sáng|rõ hơn|GẤP ĐÔI").split("|"); cap = opt("--cap", "đây là câu phụ đề mẫu của style này|phụ đề").split("|")
src = a[0] if a else None; ss = float(a[1]) if len(a) > 1 else 1.0
print("style:", E.STYLE["ten"], "|", E.STYLE_PATH or "chưa có style.json → đang dùng style trung tính tạm")
print("font chính:", Path(E.F_MAIN.path()).name, "· nhấn:", Path(E.F_KEY.path()).name, "· phụ:", Path(E.F_SUB.path()).name,
      "· phụ đề:", Path(E.F_CAPTION.path()).name, "· hiệu ứng:", E.Word._A.get("hieu_ung"))

def bg(W, H):
    if src:
        rd = E.reader_for(Path(src), ss, W, H, fps=30, grade=E.GRADE)
        try: return E.frame_from(rd, W, H, 1.0, (.5, .5)).convert("RGBA")
        finally: rd.close()
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): v = int(40 + 50 * y / H); d.line([(0, y), (W, y)], fill=(v, v + 4, v + 10, 255))
    return im

def lines(W, H, t0=0.0, t_out=99):
    """2 dòng chữ động mẫu: (chữ chính + chữ phụ) / CHỮ NHẤN — cỡ theo khung."""
    k = min(W, H) / 1080; out = []
    l1 = [E.Word(txt[0], "w", round(100 * k), t0, t_out)] + ([E.Word(txt[1], "it", round(72 * k), t0 + 0.25, t_out)] if len(txt) > 1 else [])
    out.append(E.layout_line(l1, int(H * 0.40), W, H))
    if len(txt) > 2: out.append(E.layout_line([E.Word(txt[2], "k", round(130 * k), t0 + 0.5, t_out)], int(H * 0.40 + 150 * k), W, H))
    return out

def scene(W, H, t, base):
    E.S = min(W, H) / 1080; P = E.STYLE["phu_de"]; fr = base.copy()
    if E.STYLE["chu_dong"].get("bat", True):
        for pl in lines(W, H):
            for w, x, y in pl: w.draw(fr, t, x, y)
    if P.get("bat", True):
        im = E.cap_img(cap[0], round((P["co_doc"] if H > W else P["co_ngang"]) * E.S), E.F_CAPTION, W=W, keyword=cap[1] if len(cap) > 1 else None)
        E.paste_scaled(fr, im, W / 2, int(H * (P["y_doc"] if H > W else P["y_ngang"])), 1.0)
    return fr.convert("RGB")

hold = E.Word.IN + 0.8
s16 = scene(1920, 1080, hold, bg(1920, 1080)).resize((960, 540)); s9 = scene(1080, 1920, hold, bg(1080, 1920)).resize((304, 540))
sheet = Image.new("RGB", (960 + 304 + 30, 560), (15, 15, 17)); sheet.paste(s16, (10, 10)); sheet.paste(s9, (980, 10)); sheet.save(OUT / "preview.png")

# clip 3 s thấy hiệu ứng chữ vào → đứng → ra (khung theo style, mặc định 16:9 720p)
W, H = (720, 1280) if E.STYLE.get("khung") == "9x16" else (1280, 720)
base = bg(W, H); E.S = min(W, H) / 1080; enc = E.Encoder(OUT / "preview.mp4", W, H, 30); ls = lines(W, H, 0.2, 2.3)
for i in range(90):
    t = i / 30; fr = base.copy()
    if E.STYLE["chu_dong"].get("bat", True):
        for pl in ls:
            for w, x, y in pl: w.draw(fr, t, x, y)
    enc.write(fr)
enc.close()
print("OK →", OUT / "preview.png", "·", OUT / "preview.mp4")
