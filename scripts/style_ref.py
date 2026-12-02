#!/usr/bin/env python3
"""Phân tích CLIP MẪU người dùng muốn làm giống → số liệu để Claude viết style.json (Claude vẫn phải XEM ẢNH để đoán font/màu chữ).
Dùng:  <python> scripts/style_ref.py <clip_mẫu> [thư_mục_ra=style_ref/<tên clip>]
Ra:   report.json (khung, fps, thời lượng, số cảnh, độ dài cảnh TB, nhịp cắt, độ sáng/bão hoà/ấm-lạnh, có lời không, khoảng lặng)
      sheet_1fps.jpg (1 khung/giây) · sheet_cuts.jpg (khung ngay sau mỗi lần cắt cảnh) · crops_text.jpg (dải trên/giữa/dưới phóng to để soi chữ)
Clip của kênh khác chỉ để học style, không đưa hình/tiếng vào bản dựng."""
import sys, os, json, re, subprocess, math
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent)); import e365 as E
import numpy as np
from PIL import Image
src = Path(sys.argv[1]).expanduser(); ROOT = Path(__file__).resolve().parents[1]
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "style_ref" / src.stem; out.mkdir(parents=True, exist_ok=True)
info = E.probe(src); dur = info["dur"]; W, H = info["w"], info["h"]
print(f"clip mẫu: {src.name} {W}x{H} {info['fps']:.2f} fps {dur:.1f}s")

# 1. cắt cảnh: ffmpeg scene score
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-vf", "scale=320:-2,select='gt(scene,0.30)',showinfo", "-an", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r)]
bounds = [0.0] + cuts + [dur]; shots = [b - a for a, b in zip(bounds, bounds[1:]) if b - a > 0.05]

# 2. màu: lấy 1 khung/giây nhỏ
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", "fps=1,scale=160:-2,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
fw = 160; fh = int(round(H * 160 / W / 2) * 2); n = len(raw) // (fw * fh * 3)
fr = np.frombuffer(raw[:n * fw * fh * 3], np.uint8).reshape(n, fh, fw, 3).astype(float) / 255 if n else np.zeros((1, 2, 2, 3))
mx, mn = fr.max(-1), fr.min(-1); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
bright = float(fr.mean()); satm = float(sat.mean()); warm = float((fr[..., 0] - fr[..., 2]).mean())

# 3. tiếng: lời / lặng / độ lớn
sil = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "silencedetect=n=-35dB:d=0.4", "-vn", "-f", "null", "-"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
nsil = len(re.findall("silence_end", sil))
try: lufs = E.loudness(src)[0]
except Exception: lufs = None

rep = dict(file=str(src), khung=f"{W}x{H}", ti_le="9x16" if H > W else "16x9" if W > H else "1x1", fps=round(info["fps"], 3), thoi_luong=round(dur, 2),
           so_canh=len(shots), canh_tb_giay=round(float(np.mean(shots)), 2) if shots else None,
           canh_ngan_nhat=round(min(shots), 2) if shots else None, canh_dai_nhat=round(max(shots), 2) if shots else None,
           cat_moi_phut=round(len(cuts) / max(dur / 60, 1e-6), 1), moc_cat=[round(c, 2) for c in cuts],
           do_sang=round(bright, 3), bao_hoa=round(satm, 3), am_lanh=round(warm, 3),
           goi_y_mau=("toi" if bright < 0.28 else "sang" if bright > 0.6 else "trung_tinh") + (" · ấm" if warm > 0.05 else " · lạnh" if warm < -0.03 else "")
           + (" · trắng đen" if satm < 0.06 else ""), khoang_lang_04s=nsil, lufs=lufs)
(out / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")

# 4. ảnh để Claude xem
cs = str(ROOT / "scripts/contact_sheet.py")
subprocess.run([sys.executable, cs, str(out / "sheet_1fps.jpg"), str(src), "1" if dur <= 90 else str(round(60 / dur, 3)), "6"], check=True, stdout=subprocess.DEVNULL)
marks = [min(c + 0.15, dur - 0.05) for c in cuts[:35]] or [dur * k / 8 for k in range(8)]
subprocess.run([sys.executable, cs, str(out / "sheet_cuts.jpg"), *[f"{src}@{t:.2f}" for t in marks]], check=True, stdout=subprocess.DEVNULL)
# dải chữ phóng to (chữ thường nằm ở trên / giữa / dưới) — 4 mốc
tiles = []
for t in [dur * k / 5 for k in range(1, 5)]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", "-vf", "scale=720:-2,format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    hh = len(raw) // (720 * 3)
    if hh: tiles.append(Image.frombytes("RGB", (720, hh), raw[:720 * hh * 3]))
if tiles:
    sheet = Image.new("RGB", (720 * len(tiles), tiles[0].height), (0, 0, 0))
    for i, t in enumerate(tiles): sheet.paste(t, (720 * i, 0))
    sheet.save(out / "crops_text.jpg", quality=88)
print(json.dumps(rep, ensure_ascii=False, indent=2))
print(f"\nẢNH CẦN XEM: {out/'sheet_1fps.jpg'} · {out/'sheet_cuts.jpg'} · {out/'crops_text.jpg'}")
print("→ xem ảnh: kiểu chữ (đậm/mảnh, có chân/không chân, viết hoa?), màu chữ + màu nhấn, viền/nền hộp, vị trí phụ đề, chữ hiện kiểu gì, mức chèn hình;")
print("  nhận giọng clip mẫu nếu cần biết nhịp nói: <python> scripts/transcribe.py <clip> <out>/words.json")
