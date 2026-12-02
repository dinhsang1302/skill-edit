#!/usr/bin/env python3
"""Kiểm tra máy cho Skill Edit (Mac hoặc Windows). Chạy từ thư mục làm việc:  <python> scripts/check_env.py
In OK/THIẾU từng mục kèm lệnh sửa. Thoát mã 1 nếu còn THIẾU."""
import os, sys, shutil, subprocess, importlib
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]; os.chdir(ROOT); sys.path.insert(0, str(ROOT / "scripts"))
FAIL = []
def ok(m): print("  OK    " + m)
def bad(m): print("  THIẾU " + m); FAIL.append(m)
def opt(m): print("  (tuỳ) " + m)
R = lambda c: subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
WIN, MAC = sys.platform.startswith("win"), sys.platform == "darwin"
print(f"== Nền tảng: {'Windows' if WIN else 'macOS' if MAC else sys.platform}")
print("== ffmpeg")
if not shutil.which("ffmpeg"): bad("ffmpeg (Mac: brew install ffmpeg · Windows: winget install Gyan.FFmpeg)")
else:
    ok(R(["ffmpeg", "-version"]).splitlines()[0][:60]); ff = R(["ffmpeg", "-hide_banner", "-filters"])
    for x in ["overlay", "eq", "loudnorm", "sidechaincompress", "silencedetect", "tile"]:
        (ok if f" {x} " in ff else bad)(f"filter {x}")
    enc = R(["ffmpeg", "-hide_banner", "-encoders"]); acc = R(["ffmpeg", "-hide_banner", "-hwaccels"])
    (ok if "libx264" in enc else bad)("encoder libx264")
    if MAC: (ok if "videotoolbox" in acc and " scale_vt " in ff else opt)("videotoolbox + scale_vt (GPU Mac)")
    else: (ok if "cuda" in acc and "h264_nvenc" in enc and shutil.which("nvidia-smi") else opt)("GPU NVIDIA (NVDEC/NVENC) — không có thì chạy CPU, chậm hơn")
print("== Python", sys.version.split()[0])
for m, pipn in [("numpy", "numpy"), ("scipy", "scipy"), ("PIL", "pillow")]:
    try: importlib.import_module(m); ok(m)
    except ImportError: bad(f"{m} (pip install {pipn})")
asr = "mlx_whisper" if MAC else "faster_whisper"
try: importlib.import_module(asr); ok(f"{asr} (nhận giọng)")
except ImportError: bad(f"{asr} (pip install {asr.replace('_', '-')})")
print("== Style + font (dùng font CÓ SẴN trong máy, không tải thêm)")
import e365
if e365.STYLE_PATH: ok(f"style.json: {e365.STYLE['ten']}")
else: opt("chưa có style.json → hỏi người dùng style (mô tả / clip mẫu) rồi viết style.json — xem CAI-DAT.md bước 6")
for role, f in [("chữ chính", e365.F_MAIN), ("chữ nhấn", e365.F_KEY), ("chữ phụ", e365.F_SUB), ("phụ đề", e365.F_CAPTION)]:
    try: ok(f"font {role}: {Path(f.path()).name} (gõ được tiếng Việt)")
    except FileNotFoundError as e: bad(f"font {role}: {e}")
print("== GPU dựng: e365.HW =", e365.HW, "(vt = Mac, cuda = NVIDIA, none = CPU)")
mus = [p for p in (ROOT / "assets/music").rglob("*") if p.suffix.lower() in (".mp3", ".wav")]
(ok if mus else bad)(f"nhạc nền assets/music ({len(mus)} file)" + ("" if mus else " → <python> scripts/music.py --install"))
for s in ["e365.py", "build_template.py", "transcribe.py", "words_to_caps.py", "contact_sheet.py", "qc.py", "new_project.py", "music.py",
          "fonts.py", "style_ref.py", "style_preview.py"]:
    (ok if (ROOT / "scripts" / s).exists() else bad)("scripts/" + s)
r = subprocess.run([sys.executable, "scripts/e365.py", "--selftest"], capture_output=True, text=True, encoding="utf-8", errors="replace")
(ok if r.returncode == 0 and "OK" in r.stdout else bad)("e365 selftest" + ("" if r.returncode == 0 else " → " + r.stderr[-300:]))
print("KẾT QUẢ: đủ để dựng." if not FAIL else f"KẾT QUẢ: còn thiếu {len(FAIL)} mục (xem dòng THIẾU).")
sys.exit(1 if FAIL else 0)
