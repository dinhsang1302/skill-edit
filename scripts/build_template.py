#!/usr/bin/env python3
"""Mẫu build Skill Edit cho 1 dự án (thư viện scripts/e365.py). Chữ, màu, font, hiệu ứng, nhạc lấy từ style.json của người dùng.

Làm gì: dựng clip theo danh sách đoạn SEGS — mỗi đoạn = 1 câu lời (keep = khúc giữ lại trong nguồn tiếng),
hình = các shot (clip/ảnh + giây nguồn + zoom/tâm), phụ đề PNG, chữ động theo từng từ (tuỳ chọn).
Render từng đoạn, cache theo nội dung đoạn → sửa đoạn nào chỉ render lại đoạn đó.
Âm thanh: cắt lời theo keep (fade mỗi mối cắt), nhạc nền duck theo giọng, chuẩn -14 LUFS / true peak -1,5 dB.

Cách dùng (<python> = .venv/bin/python trên Mac, .venv\\Scripts\\python trên Windows):
  <python> projects/<X>/work/build.py            # nháp 720p → output/<NAME>_<ratio>_v<VER>_nhap.mp4
  <python> projects/<X>/work/build.py 01 03      # chỉ render đoạn 01, 03 để xem nhanh
  FINAL=1 VER=2 <python> projects/<X>/work/build.py   # bản giao 1080p (libx264) → output/<NAME>_<ratio>_v2.mp4
  PowerShell: $env:FINAL=1; $env:VER=2; .venv\\Scripts\\python projects\\<X>\\work\\build.py; Remove-Item Env:FINAL,Env:VER
Mỗi lần sửa tăng VER, không ghi đè bản cũ. SKIP_CHECK=1 bỏ soát bố cục (chỉ khi đã xem bằng mắt).
"""
import os, sys, json, hashlib, numpy as np
from pathlib import Path

PRJ = Path(__file__).resolve().parents[1]                  # projects/<X>
ROOT = next(p for p in [PRJ, *PRJ.parents] if (p / "scripts/e365.py").exists())
sys.path.insert(0, str(ROOT / "scripts"))
import e365 as E

# ---------------- CẤU HÌNH ----------------
NAME = "Demo"                                               # tên ngắn trong tên file giao
ST = E.STYLE                                                # style người dùng (<thư mục làm việc>/style.json) — xem E.STYLE_PATH
W, H, FPS = (1080, 1920, 30) if ST.get("khung") == "9x16" else (1920, 1080, 30)   # khung THIẾT KẾ; FPS = đúng fps nguồn
RATIO = "9x16" if H > W else "16x9"
THEME = "custom"                                            # vai chữ w (chính) / k (nhấn) / it (phụ) theo style.json
GRADE = E.GRADE                                             # màu hình theo style ("hinh.mau")
_P = ST["phu_de"]
CAP = dict(size=_P["co_doc"] if H > W else _P["co_ngang"], font=E.F_CAPTION, y=int(H * (_P["y_doc"] if H > W else _P["y_ngang"])))
CAPS_ON, KIN_ON = _P.get("bat", True), ST["chu_dong"].get("bat", True)
MUSIC = ST.get("nhac", "auto")                              # "auto" / "auto:tech|drive|groove|warm" (bộ Mixkit) · đường dẫn file · None
MUSIC_GAIN = 0.22
VER = int(os.environ.get("VER", "1")); FINAL = os.environ.get("FINAL") == "1"
RES = int(os.environ.get("RES") or (1080 if FINAL else 720))
OUT = PRJ / "work/seg"; OUT.mkdir(parents=True, exist_ok=True)
DELIVER = PRJ / "output" / (f"{NAME}_{RATIO}_v{VER}" + ("" if FINAL else "_nhap") + ".mp4")

def sh(o, src, ss=0.0, **p): return (o, src, ss, p)         # shot: (giây trong đoạn, file trong dự án, giây nguồn, z=(z0,z1), c=(cx,cy))
def K(y, *words, x=None, align="center", end=None):        # 1 dòng chữ động; words = (giây nguồn, chữ, kiểu w|k|it, cỡ)
    return dict(y=y, x=x, align=align, words=list(words), end=end)

# keep: [(a,b)] giây nguồn tiếng giữ lại; (None, d) = khoảng lặng d giây
# a: file tiếng của đoạn (video người nói, hoặc file voice wav/mp3)
# shots: hình của đoạn; cảnh người nói dùng cùng file với "a" và cùng giây nguồn để khớp môi
# caps: [(giây nguồn, "câu phụ đề", "keyword hoặc None")] — lấy từ transcript ĐÃ HIỆU ĐÍNH (scripts/words_to_caps.py)
# kin: chữ động lớn theo style (w chính · k nhấn · it phụ); dùng nhiều/ít theo style.json "chu_dong.muc_do". Khi chữ động hiện, phụ đề tự ẩn.
SEGS = [
    dict(id="01", a="input/demo.mp4", keep=[(0.0, 3.4)], shots=[sh(0, "input/demo.mp4", 0.0, z=(1.0, 1.06), c=(.5, .45))],
         caps=[], kin=[K(int(H * 0.40), (0.2, "Chạy", "w", 110), (0.5, "thử", "it", 80)),
                       K(int(H * 0.40) + 170, (0.6, "SKILL EDIT", "k", 120))]),
    dict(id="02", a="input/demo.mp4", keep=[(3.6, 5.8)], shots=[sh(0, "input/demo.mp4", 3.6, z=(1.1, 1.2), c=(.5, .5))],
         caps=[(3.7, "đây là phụ đề chạy thử", "phụ đề")], kin=[]),
]

# ---- đổi khung thiết kế → khung render: mọi toạ độ, cỡ chữ nhân E.S ----
E.S = RES / min(W, H)
W, H = round(W * E.S / 2) * 2, round(H * E.S / 2) * 2
CAP = dict(CAP, size=round(CAP["size"] * E.S), y=round(CAP["y"] * E.S))
for _s in SEGS:
    for ln in _s.get("kin", []):
        ln["y"] = round(ln["y"] * E.S); ln["x"] = None if ln["x"] is None else round(ln["x"] * E.S)
        ln["words"] = [(t, txt, sty, round(size * E.S)) for t, txt, sty, size in ln["words"]]
# ------------------------------------------

def seg_len(s): return E.keep_len(s["keep"], FPS)
def s2o(s, t): return E.src2out(s["keep"], t)

def kin_placed(s):
    L = seg_len(s); res = []
    if not KIN_ON: return res
    for ln in s.get("kin", []):
        t_out = s2o(s, ln["end"]) if ln["end"] else L - E.Word.OUT - 0.05
        ws = [E.Word(txt, sty, size, s2o(s, t), t_out, slide=-1 if i % 2 == 0 else 1, theme=THEME)
              for i, (t, txt, sty, size) in enumerate(ln["words"])]
        pl = E.layout_line(ws, ln["y"], W, H, ln["x"], ln["align"])
        res.append((pl, min(w.t_in for w in ws), max(w.t_out for w in ws) + E.Word.OUT))
    return res

def caps_of(s):
    if not CAPS_ON: return []
    L = seg_len(s); c = [(s2o(s, t), txt, kw) for t, txt, kw in s["caps"]]
    return [(o, c[i + 1][0] if i + 1 < len(c) else L, E.cap_img(txt, CAP["size"], CAP["font"], W=W, keyword=kw))
            for i, (o, txt, kw) in enumerate(c)]

def check(s):
    """Soát trước khi render: chữ động tràn khung / đè phụ đề / chữ không đủ thời gian đứng."""
    items = [(f"kin{j}", E.line_box(pl), a, b) for j, (pl, a, b) in enumerate(kin_placed(s))]
    kin_t = [(a, b) for _, _, a, b in items]
    for i, (a, b, im) in enumerate(caps_of(s)):
        if not any(x < b and a < y for x, y in kin_t):
            items.append((f"cap{i}", (W // 2 - im.width // 2, CAP["y"] - im.height // 2, W // 2 + im.width // 2, CAP["y"] + im.height // 2), a, b))
    errs = [f"đoạn {s['id']}: {e}" for e in E.check_layout(items, W, H)]
    L = seg_len(s)
    for pl, a, b in kin_placed(s):
        if b > L + 0.01: errs.append(f"đoạn {s['id']}: chữ '{pl[0][0].text}…' cần tới {b:.2f}s > đoạn {L:.2f}s → cho hiện sớm hơn hoặc bỏ bớt")
    return errs

def render_seg(s, path):
    L = seg_len(s); caps = caps_of(s); kins = kin_placed(s); N = round(L * FPS)
    tmp = path.with_suffix(".part.mp4")
    enc = E.Encoder(tmp, W, H, FPS, final=FINAL); shots = s["shots"]; rd = None; cur = -1
    for i in range(N):
        t = i / FPS
        k = max(j for j, x in enumerate(shots) if x[0] <= t + 1e-6)
        o0, src, ss, p = shots[k]; o1 = shots[k + 1][0] if k + 1 < len(shots) else L
        z0, z1 = p.get("z", (1, 1))
        if k != cur:
            if rd: rd.close()
            rd = E.reader_for(PRJ / src, ss + (t - o0), W, H, z=(z0, z1), fps=FPS, grade=GRADE); cur = k
        z = z0 + (z1 - z0) * E.smooth((t - o0) / max(o1 - o0, 1e-3))
        fr = E.frame_from(rd, W, H, z, p.get("c", (.5, .5))).convert("RGBA")
        kin_on = any(a <= t <= b for _, a, b in kins)
        for a, b, im in caps:                               # phụ đề nhường chỗ khi chữ động hiện
            if a <= t < b and not kin_on: E.paste_scaled(fr, im, W / 2, CAP["y"], E.pop_scale(t - a))
        for pl, _, _ in kins:
            for w, x, y in pl: w.draw(fr, t, x, y)
        enc.write(fr)
    rd.close(); enc.close(); tmp.rename(path)

def seg_hash(s):
    src = Path(__file__).read_text(encoding="utf-8") + Path(E.__file__).read_text(encoding="utf-8") + json.dumps(ST, sort_keys=True, ensure_ascii=False)
    return hashlib.md5((json.dumps(s, sort_keys=True, ensure_ascii=False, default=str) + src + str(FINAL) + str(RES) + str(FPS)).encode()).hexdigest()[:10]

def job(s):
    p = OUT / f"seg_{s['id']}_{seg_hash(s)}.mp4"
    if not p.exists(): render_seg(s, p)
    return p

def audio(total):
    parts = []
    for s in SEGS:
        f = OUT / f"v_{s['id']}.wav"; E.cut_voice(PRJ / s["a"], s["keep"], seg_len(s), f); parts.append(f)
    E.concat(parts, OUT / "voice.wav", audio_wav=True)
    SR = 48000; NS = int(total * SR); t = np.arange(NS) / SR; mus = np.zeros(NS)
    mpath, mdesc = E.resolve_music(MUSIC, str(PRJ.name)); print("nhạc nền:", mdesc)
    if mpath: mus = E.music_bed(mpath, NS) * np.clip(t / .3, 0, 1) * np.clip((total - t) / 1.5, 0, 1) * MUSIC_GAIN
    E.write_wav(OUT / "music.wav", mus); E.write_wav(OUT / "sfx.wav", np.zeros(NS))
    E.final_mix(OUT / "voice.wav", OUT / "sfx.wav", OUT / "music.wav", OUT / "mix.wav")

if __name__ == "__main__":
    print(f"render {W}x{H} {'BẢN GIAO' if FINAL else 'NHÁP'} {RES}p · style: {ST['ten']} ({E.STYLE_PATH or 'chưa có style.json'})")
    only = sys.argv[1:]; todo = [s for s in SEGS if not only or s["id"] in only]
    errs = sum((check(s) for s in todo), [])
    if errs and os.environ.get("SKIP_CHECK") != "1": raise SystemExit("Soát bố cục lỗi:\n  " + "\n  ".join(errs))
    paths = [job(s) for s in todo]                          # tuần tự từng đoạn
    if only: print("\n".join(map(str, paths))); sys.exit()
    E.concat(paths, OUT / "video.mp4")
    total = sum(seg_len(s) for s in SEGS); audio(total)
    DELIVER.parent.mkdir(exist_ok=True); E.mux(OUT / "video.mp4", OUT / "mix.wav", DELIVER)
    li, tp = E.loudness(DELIVER); print(f"OK {DELIVER}  {total:.2f}s  {li:.1f} LUFS / TP {tp:.1f}")
