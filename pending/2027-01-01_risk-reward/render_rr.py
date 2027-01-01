import sys, math, random, subprocess, os
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 36.0
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
RED = (255, 32, 64); GOLD = (255, 200, 40); WHITE = (246, 246, 246); GREY = (150, 150, 150)

def clip(x): return max(0.0, min(1.0, x))
def eo(x): x = clip(x); return 1 - (1 - x) ** 3
def eback(x):
    x = clip(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- text sprites ----------
_cache = {}
def sprite(text, size, color=WHITE, wght=900):
    key = (text, size, color, wght)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    l, t, r, b = f.getbbox(text)
    pad = 20
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=color + (255,))
    a = np.array(im).astype(np.float32)
    al = a[..., 3:4] / 255.0
    bgra = np.concatenate([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]], axis=2).astype(np.uint8)
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), np.uint8); buf[:, :w] = bgra
    surf = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)
    _cache[key] = (surf, w, h)
    return _cache[key]

class F:  # per-frame drawing state
    def __init__(self):
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); self.c = cairo.Context(self.s)
        self.g = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); self.gc = cairo.Context(self.g)
    def both(self, glow):
        return [(self.c, 1.0)] + ([(self.gc, glow)] if glow > 0 else [])

def text(fr, s, size, color, x, y, alpha=1, scale=1, glow=0.0, anchor="c", rot=0):
    if alpha <= 0.003: return
    surf, w, h = sprite(s, size, color)
    scale *= min(1.0, 900 / (w - 40))
    for ctx, k in fr.both(glow):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale)
        ox = -w / 2 if anchor == "c" else (-20 if anchor == "l" else -w + 20)
        ctx.set_source_surface(surf, ox, -h / 2); ctx.paint_with_alpha(clip(alpha * k)); ctx.restore()

def pop(t, t0, d=0.28):
    p = (t - t0) / d
    if p <= 0: return 0, 0.7
    return eo(p * 1.6), 0.72 + 0.28 * eback(p)

def textw(s, size):
    return sprite(s, size)[1] - 40

def col(c, a=1): return (c[0] / 255, c[1] / 255, c[2] / 255, a)

def stroke(fr, c, a, lw, glow=0.0):
    pass

def scribble(fr, cx, cy, rx, ry, p, color=RED, a=1, glow=1.0, seed=1):
    if p <= 0 or a <= 0: return
    rnd = random.Random(seed)
    for ctx, k in fr.both(glow):
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.12)
        ctx.set_source_rgba(*col(color, a * k)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        n = 90; tot = 1.25
        for i in range(int(n * clip(p))):
            th = 2 * math.pi * tot * i / n - 1.9
            j = 1 + 0.05 * math.sin(i * 0.4 + seed)
            x, y = rx * j * math.cos(th), ry * j * math.sin(th)
            ctx.line_to(x, y) if i else ctx.move_to(x, y)
        ctx.stroke()
        if p > 0.6:  # sparks
            rr = random.Random(seed + 7)
            for i in range(6):
                th = rr.uniform(0, 6.28); d = rr.uniform(1.0, 1.35)
                x, y = rx * d * math.cos(th), ry * d * math.sin(th); s = rr.uniform(6, 12) * eo((p - 0.6) * 3)
                ctx.move_to(x - s, y); ctx.line_to(x + s, y); ctx.move_to(x, y - s); ctx.line_to(x, y + s)
            ctx.set_line_width(3); ctx.stroke()
        ctx.restore()

def stick(fr, x, yf, h, pose, color=WHITE, a=1, glow=0.5, t=0, rot=0):
    lw = h * 0.085; hr = h * 0.105
    hip = (0, -h * 0.47); neck = (0, -h * 0.80); head = (0, -h * 0.80 - hr * 1.15)
    if pose == "phone":
        limbs = [[hip, (-h*.09, -h*.24), (-h*.11, 0)], [hip, (h*.07, -h*.24), (h*.10, 0)],
                 [neck, (h*.14, -h*.66), (h*.12, -h*.86)], [neck, (-h*.12, -h*.62), (-h*.14, -h*.45)]]
    elif pose == "fall":
        w = math.sin(t * 9) * h * 0.03
        limbs = [[hip, (-h*.13, -h*.30), (-h*.05, -h*.12)], [hip, (h*.12, -h*.32), (h*.06, -h*.12)],
                 [neck, (-h*.20, -h*.95 + w), (-h*.30, -h*1.06 + w)], [neck, (h*.20, -h*.95 - w), (h*.32, -h*1.05 - w)]]
    else:  # point
        limbs = [[hip, (-h*.08, -h*.24), (-h*.12, 0)], [hip, (h*.07, -h*.24), (h*.11, 0)],
                 [neck, (h*.20, -h*.80), (h*.40, -h*.92)], [neck, (-h*.10, -h*.62), (-h*.13, -h*.45)]]
    for ctx, k in fr.both(glow):
        ctx.save(); ctx.translate(x, yf); ctx.rotate(rot)
        ctx.set_source_rgba(*col(color, a * k)); ctx.set_line_width(lw)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(*hip); ctx.line_to(*neck); ctx.stroke()
        for L in limbs:
            ctx.move_to(*L[0]); [ctx.line_to(*p) for p in L[1:]]; ctx.stroke()
        ctx.arc(head[0], head[1], hr, 0, 6.29); ctx.fill()
        if pose == "phone":
            ctx.set_source_rgba(*col(RED, a * k)); ctx.rectangle(h*.06, -h*1.02, h*.13, h*.21); ctx.fill()
        ctx.restore()

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -1.57, 0); ctx.arc(x + w - r, y + h - r, r, 0, 1.57)
    ctx.arc(x + r, y + h - r, r, 1.57, 3.14); ctx.arc(x + r, y + r, r, 3.14, 4.71); ctx.close_path()

def chip(fr, label, x, y, a, sc, color=WHITE, glow=0.4):
    if a <= 0: return
    tw = textw(label, 46); w = tw + 70; h = 92
    for ctx, k in fr.both(glow):
        ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
        rrect(ctx, -w / 2, -h / 2, w, h, 46); ctx.set_source_rgba(0, 0, 0, a); ctx.fill_preserve()
        ctx.set_source_rgba(*col(color, a * k)); ctx.set_line_width(5); ctx.stroke(); ctx.restore()
    text(fr, label, 46, color, x, y, a, sc)

# ---------- static background ----------
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgb(0.02, 0.02, 0.025); c.paint()
    g = cairo.RadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.45, 1100)
    g.add_color_stop_rgba(0, 0.09, 0.07, 0.03, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.set_source(g); c.paint()
    rr = random.Random(3)
    for i in range(140):
        c.set_source_rgba(1, 1, 1, rr.uniform(0.08, 0.4)); c.arc(rr.uniform(0, W), rr.uniform(0, H), rr.uniform(0.8, 2.2), 0, 6.29); c.fill()
    return s

def make_wm():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    surf, w, h = sprite("XAU", 400, GOLD); c.set_source_surface(surf, W / 2 - w / 2, 860 - h / 2); c.paint_with_alpha(0.085)
    surf, w, h = sprite("DISTRICT", 190, WHITE); c.set_source_surface(surf, W / 2 - w / 2, 1080 - h / 2); c.paint_with_alpha(0.07)
    return s

BG = make_bg(); WM = make_wm()


# ---------- scenes: risk/reward & breakeven win rate ----------
END = 28.7
def ground(fr, y=1424, a=0.9):
    fr.c.set_source_rgba(1, 1, 1, a); fr.c.set_line_width(5); fr.c.move_to(0, y); fr.c.line_to(W, y); fr.c.stroke()

def S1(fr, t):  # 0 - 3.3
    a, s = pop(t, 0.0); text(fr, "you think you need to win", 52, WHITE, 90, 330, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 1.0); text(fr, "MOST OF YOUR", 118, WHITE, W / 2, 520, a, s, glow=0.3)
    a, s = pop(t, 1.55, 0.22); text(fr, "TRADES?", 170, GOLD, W / 2, 680, a, s, glow=1.1)
    a, s = pop(t, 2.48, 0.2); text(fr, "WRONG.", 200, RED, W / 2, 900, a, s, glow=1.4, rot=-0.05)
    scribble(fr, W / 2, 900, 380, 125, (t - 2.6) / 0.45, RED, seed=3)
    stick(fr, W / 2, 1420, 300, "phone", WHITE, eo((t - 0.2) / 0.4), 0.5); ground(fr)

def bars(fr, t, t0, risk, reward, rcol):
    base = 1380; unit = 230; g = eo((t - t0) / 0.5)
    ground(fr, base, 0.9 * g)
    for cx, v, c, lab, val, t1 in [(330, risk, RED, "RISK", "$1", t0), (750, reward, rcol, "REWARD", val_r(reward), t0 + 0.9)]:
        k = eo((t - t1) / 0.45); hh = unit * v * k
        if k <= 0: continue
        for cc, gg in fr.both(1.0):
            cc.set_source_rgba(*col(c, gg)); cc.rectangle(cx - 100, base - hh, 200, hh); cc.fill()
        text(fr, val, 80, c, cx, base - hh - 60, k, glow=0.8)
        text(fr, lab, 42, WHITE, cx, base + 50, k)
def val_r(v): return "$0.50" if v < 1 else "$2"

def S2(fr, t):  # 3.3 - 12.0
    on1 = clip(1 - (t - 4.55) / 0.12)
    a, s = pop(t, 3.36); text(fr, "LOOK AT THE", 120, WHITE, W / 2, 560, a * on1, s, glow=0.3)
    a, s = pop(t, 3.76, 0.22); text(fr, "MATH.", 220, GOLD, W / 2, 760, a * on1, s, glow=1.4)
    scribble(fr, W / 2, 760, 330, 130, (t - 3.9) / 0.45, GOLD, on1, seed=5)
    if t < 4.6: return
    a, s = pop(t, 4.64); text(fr, "risk $1 to make $0.50", 56, WHITE, 90, 300, a, 1, anchor="l", glow=0.2)
    bars(fr, t, 4.7, 1.0, 0.5, WHITE)
    a, s = pop(t, 7.36); text(fr, "YOU NEED TO WIN", 90, WHITE, W / 2, 450, a, s, glow=0.3)
    p = eo((t - 7.9) / 0.9); a, s = pop(t, 7.9, 0.22)
    text(fr, f"{round(67 * p)}%", 190, RED, W / 2, 620, a, s, glow=1.3)
    a, s = pop(t, 9.6); text(fr, "JUST TO BREAK EVEN.", 74, WHITE, W / 2, 790, a, s, glow=0.3)
    a, s = pop(t, 11.04, 0.18); text(fr, "DAMN.", 150, RED, W / 2, 950, a, s, glow=1.4, rot=0.05)
    scribble(fr, W / 2, 620, 300, 110, (t - 8.9) / 0.5, RED, seed=7)

def S3(fr, t):  # 12.0 - 22.4
    on1 = clip(1 - (t - 13.0) / 0.12)
    a, s = pop(t, 12.0); text(fr, "NOW", 150, WHITE, W / 2, 560, a * on1, s, glow=0.3)
    a, s = pop(t, 12.24, 0.22); text(fr, "FLIP IT.", 200, GOLD, W / 2, 740, a * on1, s, glow=1.4, rot=-0.04 * (1 - eo((t - 12.24) / 0.3)))
    if t < 13.0: return
    a, s = pop(t, 13.12); text(fr, "risk $1 to make $2", 56, WHITE, 90, 300, a, 1, anchor="l", glow=0.2)
    if t < 17.9:
        bars(fr, t, 13.1, 1.0, 2.0, GOLD)
        a, s = pop(t, 15.36); text(fr, "BREAK EVEN DROPS TO", 74, WHITE, W / 2, 420, a, s, glow=0.3)
        p = eo((t - 16.4) / 0.8); a, s = pop(t, 16.4, 0.22)
        if t >= 16.4: text(fr, f"{round(67 - 34 * p)}%", 190, GOLD, W / 2, 590, a, s, glow=1.3)
        scribble(fr, W / 2, 590, 300, 110, (t - 17.2) / 0.45, GOLD, seed=9)
        return
    a, s = pop(t, 17.96); text(fr, "LOSE 2 OUT OF 3...", 96, WHITE, W / 2, 450, a, s, glow=0.3)
    for i, (tt, ok) in enumerate([(18.4, False), (18.7, False), (19.25, True)]):
        a, s = pop(t, tt, 0.22)
        if a <= 0: continue
        cx = 230 + i * 310; cy = 800; c = GOLD if ok else RED
        for cc, g in fr.both(1.0 if ok else 0.7):
            cc.save(); cc.translate(cx, cy); cc.scale(s, s)
            rrect(cc, -120, -120, 240, 240, 36); cc.set_source_rgba(*col(c, g * a)); cc.set_line_width(7); cc.stroke()
            cc.set_line_width(16); cc.set_line_cap(cairo.LINE_CAP_ROUND)
            if ok: cc.move_to(-55, 0); cc.line_to(-15, 45); cc.line_to(60, -50)
            else: cc.move_to(-50, -50); cc.line_to(50, 50); cc.move_to(50, -50); cc.line_to(-50, 50)
            cc.stroke(); cc.restore()
        text(fr, "+$2" if ok else "-$1", 60, c, cx, cy + 180, a, glow=0.6)
    a, s = pop(t, 19.9, 0.22); text(fr, "-$1 -$1 +$2 = $0", 80, WHITE, W / 2, 1160, a, s, glow=0.3)
    a, s = pop(t, 20.3, 0.22); text(fr, "STILL FLAT.", 150, GOLD, W / 2, 1330, a, s, glow=1.3)
    a, s = pop(t, 21.16); text(fr, "(before spread & fees)", 44, GREY, W / 2, 1460, a)

def S4(fr, t):  # 22.4 - END
    a, s = pop(t, 22.45); text(fr, "so stop this sh*t:", 56, WHITE, 90, 300, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 22.72); text(fr, "CUTTING WINNERS EARLY.", 80, RED, W / 2, 430, a, s, glow=1.0)
    a, s = pop(t, 24.56); text(fr, "MOVING YOUR STOP LOSS.", 80, RED, W / 2, 540, a, s, glow=1.0)
    # price chart + stop line that drifts down (the mistake)
    g = eo((t - 22.5) / 0.5)
    rr = random.Random(12); pts = []; p = 0
    for i in range(24): p += rr.uniform(-22, 16); pts.append(p)
    n = clip((t - 22.5) / 3.5) * 23
    ctx = fr.c
    for cc, gg in fr.both(0.5):
        cc.set_source_rgba(*col(WHITE, gg * g)); cc.set_line_width(6); cc.set_line_join(cairo.LINE_JOIN_ROUND)
        for i in range(int(n) + 1):
            x = 110 + i * 37; y = 880 - pts[i] * 1.6
            cc.line_to(x, y) if i else cc.move_to(x, y)
        cc.stroke()
    sl = 1000 + 260 * eo((t - 24.8) / 1.2)
    fr.c.set_source_rgba(*col(RED, 0.9 * g)); fr.c.set_line_width(5); fr.c.set_dash([20, 14])
    fr.c.move_to(90, sl); fr.c.line_to(990, sl); fr.c.stroke(); fr.c.set_dash([])
    text(fr, "STOP", 34, RED, 990, sl - 30, g, anchor="r")
    if t >= 24.9: text(fr, "↓", 80, RED, 860, sl + 60, clip((t - 24.9) / 0.2) * (0.6 + 0.4 * math.sin(t * 12)))
    a, s = pop(t, 26.36); text(fr, "FIX THE RATIO,", 112, GOLD, W / 2, 1450, a, s, glow=1.2)
    a, s = pop(t, 27.6, 0.22); text(fr, "NOT YOUR EGO.", 124, WHITE, W / 2, 1600, a, s, glow=0.5)
    scribble(fr, W / 2 + 120, 1600, 250, 85, (t - 27.8) / 0.45, RED, seed=11)

T7 = END + 0.5
def S7(fr, t):  # end card
    a = eo((t - T7) / 0.6)
    w1 = textw("XAU", 130); w2 = textw("DISTRICT", 130); tot = w1 + w2 + 10
    text(fr, "XAU", 130, GOLD, W / 2 - tot / 2, 860, a, 1, glow=1.0, anchor="l")
    text(fr, "DISTRICT", 130, WHITE, W / 2 - tot / 2 + w1 + 10, 860, a, 1, glow=0.3, anchor="l")
    ul = eo((t - T7 - 0.3) / 0.6)
    for cc, g in fr.both(0.9):
        cc.set_source_rgba(*col(GOLD, g * a)); cc.set_line_width(5)
        cc.move_to(W / 2 - 300 * ul, 945); cc.line_to(W / 2 + 300 * ul, 945); cc.stroke()
    b, s = pop(t, T7 + 0.4, 0.35); text(fr, "DM me if you're interested", 60, WHITE, W / 2, 1040, b, 1, glow=0.4)
    c = eo((t - T7 - 0.9) / 0.5)
    text(fr, "Trading involves risk. Not financial advice.", 30, GREY, W / 2, 1220, c * 0.9)
    text(fr, "Independent partner - I may earn commission.", 30, GREY, W / 2, 1265, c * 0.9)

DUR = 34.5
SCENES = [(0, 3.3, S1), (3.3, 12.0, S2), (12.0, 22.4, S3), (22.4, END, S4)]
SHAKES = [2.48, 3.76, 7.9, 11.04, 12.24, 16.4, 18.4, 18.7, 20.3, 27.6]

def frame(t):
    fr = F()
    z = 1.0; dx = dy = 0
    for (a, b, fn) in SCENES:
        if a <= t < b: z = 1 + 0.05 * (1 - eo((t - a) / 0.35))
    for h in SHAKES:
        k = clip(1 - (t - h) / 0.25) if t >= h else 0
        dx += math.sin(t * 97) * 14 * k; dy += math.cos(t * 83) * 10 * k
    for ctx in (fr.c, fr.gc):
        ctx.translate(W / 2 + dx, H / 2 + dy); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2)
    fr.c.set_source_surface(BG, 0, 0); fr.c.paint()
    endfade = clip((t - END) / 0.8)
    fr.c.set_source_surface(WM, 0, 0); fr.c.paint_with_alpha(1 - endfade)
    for (a, b, fn) in SCENES:
        if a <= t < b or (fn is S4 and t >= END):
            fn(fr, min(t, END - 0.01) if fn is S4 else t)
    if endfade > 0:
        for ctx in (fr.c, fr.gc):
            ctx.save(); ctx.identity_matrix(); ctx.set_source_rgba(0, 0, 0, endfade); ctx.paint(); ctx.restore()
    if t >= T7 - 0.1: S7(fr, t)
    fr.s.flush(); fr.g.flush()
    img = np.ndarray((H, W, 4), np.uint8, fr.s.get_data())[..., :3].copy()
    gim = np.ndarray((H, W, 4), np.uint8, fr.g.get_data())[..., :3]
    sm = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g1 = cv2.GaussianBlur(sm, (0, 0), 4)
    gs = cv2.resize(gim, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g2 = cv2.GaussianBlur(gs, (0, 0), 7)
    glow = cv2.addWeighted(g1, 0.4, g2, 1.15, 0)
    out = cv2.add(img, cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR))
    fin = clip((t - (DUR - 1.0)) / 1.0)
    if fin > 0: out = cv2.convertScaleAbs(out, alpha=1 - fin)
    return out

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        for tt in sys.argv[2:]:
            cv2.imwrite(f"still_{tt}.jpg", frame(float(tt)), [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        tmp = out.replace(".mp4", ".tmp.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))):
            p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
        if p.returncode == 0: os.rename(tmp, out)
