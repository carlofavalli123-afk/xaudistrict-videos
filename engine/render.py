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

# ---------- scenes ----------
def S1(fr, t):  # 0 - 3.2 hook
    a, s = pop(t, 0.1); text(fr, "you're not bad at trading.", 52, WHITE, 70, 330, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 1.0); text(fr, "YOU'RE BAD AT", 112, WHITE, W / 2, 520, a, s, glow=0.3)
    a, s = pop(t, 1.7, 0.22); text(fr, "LOSING.", 190, RED, W / 2, 690, a, s, glow=1.3)
    scribble(fr, W / 2 + 10, 690, 400, 130, (t - 1.85) / 0.5, RED)
    stick(fr, W / 2, 1420, 420, "phone", WHITE, eo((t - 0.2) / 0.4), 0.5)
    fr.c.set_source_rgba(1, 1, 1, 0.9); fr.c.set_line_width(5); fr.c.move_to(0, 1424); fr.c.line_to(W, 1424); fr.c.stroke()

CANDLES = None
def S2(fr, t):  # 3.2 - 8.0
    global CANDLES
    if CANDLES is None:
        rr = random.Random(5); p = 0; CANDLES = []
        for i in range(13):
            o = p; c = p + rr.uniform(-12, 34); CANDLES.append((o, c, max(o, c) + rr.uniform(4, 18), min(o, c) - rr.uniform(4, 18))); p = c
    a, s = pop(t, 3.3); text(fr, "one red candle and you", 52, WHITE, 70, 330, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 5.0); text(fr, "DOUBLE THE", 120, WHITE, W / 2, 470, a, s, glow=0.3)
    a, s = pop(t, 5.6, 0.22); text(fr, "F*CKING LOT.", 140, RED, W / 2, 620, a, s, glow=1.2)
    x0, base, cw = 110, 1260, 46
    ctx = fr.c
    for i, (o, c, hi, lo) in enumerate(CANDLES):
        k = eo((t - 3.25 - i * 0.07) / 0.2)
        if k <= 0: continue
        x = x0 + i * 58; y = lambda v: base - 220 - v * 1.6
        for cc, g in fr.both(0.4):
            cc.set_source_rgba(*col(WHITE, k * g)); cc.set_line_width(4)
            cc.move_to(x + cw / 2, y(hi)); cc.line_to(x + cw / 2, y(lo)); cc.stroke()
            cc.rectangle(x, y(max(o, c)), cw, max(4, abs(c - o) * 1.6)); cc.fill() if c < o else cc.stroke()
    # big red candle
    p = eo((t - 4.0) / 0.45)
    if p > 0:
        o = CANDLES[-1][1]; x = x0 + 13 * 58; ytop = base - 220 - o * 1.6
        hh = 520 * p
        for cc, g in fr.both(1.3):
            cc.set_source_rgba(*col(RED, g)); cc.rectangle(x, ytop, cw + 6, hh); cc.fill()
            cc.set_line_width(4); cc.move_to(x + cw / 2 + 3, ytop - 20); cc.line_to(x + cw / 2 + 3, ytop + hh + 40 * p); cc.stroke()
    # lot box
    lots = [(4.5, "0.10", WHITE), (6.0, "0.20", RED), (6.6, "0.50", RED), (7.2, "1.00", RED)]
    cur = None
    for tt, v, c in lots:
        if t >= tt: cur = (tt, v, c)
    if cur:
        tt, v, c = cur; a, s = pop(t, tt, 0.18)
        sh = (math.sin(t * 90) * 6 * clip(1 - (t - tt) / 0.3)) if v != "0.10" else 0
        bx, by = 800 + sh, 1420
        for cc, g in fr.both(0.9 if c == RED else 0.3):
            rrect(cc, bx - 140, by - 85, 280, 170, 26); cc.set_source_rgba(0, 0, 0, 1 if g == 1 else 0); cc.fill_preserve()
            cc.set_source_rgba(*col(c, g * a)); cc.set_line_width(6); cc.stroke()
        text(fr, "LOT SIZE", 34, GREY, bx, by - 42, a)
        text(fr, v, 84, c, bx, by + 22, a, s, glow=0.9 if c == RED else 0.2)
    text(fr, "x2", 70, RED, 560, 1420, clip((t - 6.0) / 0.15), 1 + 0.15 * math.sin(t * 20), glow=1)

def S3(fr, t):  # 8.0 - 12.0
    on1 = clip(1 - (t - 9.85) / 0.12)
    a, s = pop(t, 8.05); text(fr, "REVENGE", 160, WHITE, W / 2, 420, a * on1, s, glow=0.3)
    a, s = pop(t, 8.35, 0.2); text(fr, "TRADING.", 170, RED, W / 2, 580, a * on1, s, glow=1.3)
    scribble(fr, W / 2, 580, 420, 120, (t - 8.5) / 0.5, RED, on1, seed=4)
    a, s = pop(t, 10.0); text(fr, "IT FEELS LIKE CONTROL.", 76, WHITE, W / 2, 440, a, s, glow=0.3)
    a, s = pop(t, 10.8, 0.2); text(fr, "IT'S A FREE FALL.", 108, RED, W / 2, 580, a, s, glow=1.3)
    # speed lines
    rr = random.Random(9)
    for i in range(26):
        x = rr.uniform(60, W - 60); L = rr.uniform(80, 260); sp = rr.uniform(1500, 2600)
        y = (rr.uniform(0, 2400) - (t - 8) * sp) % 2400 - 200
        fr.c.set_source_rgba(1, 1, 1, rr.uniform(0.15, 0.5)); fr.c.set_line_width(rr.uniform(2, 4))
        fr.c.move_to(x, y); fr.c.line_to(x, y + L); fr.c.stroke()
    stick(fr, W / 2 + math.sin(t * 3) * 20, 1350 + math.sin(t * 5) * 14, 400, "fall", WHITE, 1, 0.6, t, math.sin(t * 2.3) * 0.12)

def S4(fr, t):  # 12.0 - 19.5
    a, s = pop(t, 12.1); text(fr, "same strategy. same market.", 50, WHITE, 70, 300, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 12.6); text(fr, "10 losses in a row.", 50, RED, 70, 370, a, 1, anchor="l", glow=0.6)
    base, top = 1300, 1300 - 560
    grow = eo((t - 12.3) / 0.6)
    n = clip((t - 13.4) / 3.0) * 10
    nA = 0.9 ** n; nB = 0.99 ** n
    # dashed start line
    fr.c.set_source_rgba(1, 1, 1, 0.75 * grow); fr.c.set_line_width(4); fr.c.set_dash([18, 14])
    fr.c.move_to(90, top); fr.c.line_to(990, top); fr.c.stroke(); fr.c.set_dash([])
    text(fr, "START", 32, WHITE, 990, top - 28, grow, anchor="r")
    fr.c.set_source_rgba(1, 1, 1, 0.9); fr.c.set_line_width(5); fr.c.move_to(60, base); fr.c.line_to(1020, base); fr.c.stroke()
    for cx, v, c, lab, risk in [(330, nA, RED, "TRADER A", "10% RISK / TRADE"), (750, nB, WHITE, "TRADER B", "1% RISK / TRADE")]:
        hh = 560 * v * grow
        for cc, g in fr.both(1.0 if c == RED else 0.35):
            cc.set_source_rgba(*col(c, g)); cc.rectangle(cx - 95, base - hh, 190, hh); cc.fill()
        text(fr, f"{v*100:.0f}%", 62, c, cx, base - hh - 50, grow, glow=0.5)
        text(fr, lab, 40, WHITE, cx, base + 50, grow)
        text(fr, risk, 30, GREY, cx, base + 98, grow)
    if 13.3 < t < 16.9:
        k = int(min(10, max(1, math.ceil(n))))
        text(fr, f"LOSS #{k}", 48, RED, W / 2, 640, 1, 1 + 0.08 * clip(1 - ((n % 1) * 4)), glow=0.8)
    a, s = pop(t, 16.6, 0.2)
    text(fr, "-65%", 90, RED, 330, 520, a, s, glow=1.2); text(fr, "-10%", 90, GOLD, 750, 520, a, s, glow=0.9)
    hide = clip((t - 17.2) / 0.15)
    # top big text replaces small
    if t > 17.2:
        for y_ in (300, 370):
            fr.c.set_source_rgba(0.02, 0.02, 0.025, hide); fr.c.rectangle(0, y_ - 40, W, 80); fr.c.fill()
        a, s = pop(t, 17.25); text(fr, "ONE IS DONE.", 96, RED, W / 2, 300, a, s, glow=1.2)
        a, s = pop(t, 18.0); text(fr, "ONE IS STILL IN THE GAME.", 62, GOLD, W / 2, 400, a, s, glow=1.0)
        scribble(fr, 750, 520, 160, 70, (t - 18.2) / 0.4, GOLD, seed=2)

def S5(fr, t):  # 19.5 - 25.5
    a, s = pop(t, 19.6); text(fr, "just to get back to breakeven:", 50, WHITE, 70, 300, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 20.2); text(fr, "TRADER A NEEDS", 44, GREY, W / 2, 470, a)
    a, s = pop(t, 20.4, 0.2); text(fr, "-65%", 120, RED, 280, 600, a, s, glow=1.0)
    a, s = pop(t, 20.7, 0.2); text(fr, "→", 110, WHITE, 520, 595, a, s)
    a, s = pop(t, 21.0, 0.2); text(fr, "+186%", 140, RED, 790, 600, a, s, glow=1.3)
    scribble(fr, 790, 600, 230, 95, (t - 21.2) / 0.45, RED, seed=6)
    a, s = pop(t, 22.0); text(fr, "TRADER B NEEDS", 44, GREY, W / 2, 800, a)
    a, s = pop(t, 22.2, 0.2); text(fr, "-10%", 120, GOLD, 280, 930, a, s, glow=0.8)
    a, s = pop(t, 22.5, 0.2); text(fr, "→", 110, WHITE, 520, 925, a, s)
    a, s = pop(t, 22.8, 0.2); text(fr, "+11%", 140, GOLD, 790, 930, a, s, glow=1.0)
    a, s = pop(t, 23.7); text(fr, "THAT'S THE WHOLE", 92, WHITE, W / 2, 1180, a, s, glow=0.3)
    a, s = pop(t, 24.2, 0.2); text(fr, "DAMN GAME.", 150, GOLD, W / 2, 1330, a, s, glow=1.3)

def S6(fr, t):  # 25.5 - 30.5
    a, s = pop(t, 25.6); text(fr, "forget the lambo sh*t.", 52, WHITE, 70, 300, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 26.1); text(fr, "it's not about being right.", 52, WHITE, 70, 370, a, 1, anchor="l", glow=0.2)
    a, s = pop(t, 26.6); text(fr, "IT'S ABOUT", 120, WHITE, W / 2, 540, a, s, glow=0.3)
    a, s = pop(t, 27.0, 0.22); text(fr, "SURVIVING.", 170, GOLD, W / 2, 710, a, s, glow=1.4)
    scribble(fr, W / 2, 710, 470, 120, (t - 27.2) / 0.5, GOLD, seed=8)
    gl = eo((t - 25.6) / 0.6)
    for cc, g in fr.both(0.8):
        cc.set_source_rgba(*col(GOLD, g * gl)); cc.set_line_width(6); cc.move_to(0, 1500); cc.line_to(W * gl, 1500); cc.stroke()
    stick(fr, 250, 1496, 430, "point", WHITE, eo((t - 25.7) / 0.4), 0.6)
    for i, (lab, c) in enumerate([("SIGNALS", WHITE), ("COPY TRADING", WHITE), ("EDUCATION", WHITE), ("INDICATOR · SOON", GOLD)]):
        a, s = pop(t, 28.0 + i * 0.35, 0.22); chip(fr, lab, 650, 930 + i * 125, a, s, c, 0.9 if c == GOLD else 0.4)

def S7(fr, t):  # 30.5 - 36 end card (drawn on black)
    a = eo((t - 31.0) / 0.6)
    w1 = textw("XAU", 130); w2 = textw("DISTRICT", 130); tot = w1 + w2 + 10
    text(fr, "XAU", 130, GOLD, W / 2 - tot / 2, 860, a, 1, glow=1.0, anchor="l")
    text(fr, "DISTRICT", 130, WHITE, W / 2 - tot / 2 + w1 + 10, 860, a, 1, glow=0.3, anchor="l")
    ul = eo((t - 31.3) / 0.6)
    for cc, g in fr.both(0.9):
        cc.set_source_rgba(*col(GOLD, g * a)); cc.set_line_width(5)
        cc.move_to(W / 2 - 300 * ul, 945); cc.line_to(W / 2 + 300 * ul, 945); cc.stroke()
    b, s = pop(t, 31.5, 0.35); text(fr, "DM me if you're interested", 60, WHITE, W / 2, 1040, b, 1, glow=0.4)
    c = eo((t - 32.0) / 0.5)
    text(fr, "Trading involves risk. Not financial advice.", 30, GREY, W / 2, 1220, c * 0.9, wght=500) if False else None
    text(fr, "Trading involves risk. Not financial advice.", 30, GREY, W / 2, 1220, c * 0.9)
    text(fr, "Independent partner - I may earn commission.", 30, GREY, W / 2, 1265, c * 0.9)

SCENES = [(0, 3.2, S1), (3.2, 8.0, S2), (8.0, 12.0, S3), (12.0, 19.5, S4), (19.5, 25.5, S5), (25.5, 30.5, S6)]
SHAKES = [1.7, 4.0, 6.0, 6.6, 7.2, 8.35, 10.8, 16.6, 17.25, 21.0, 24.2, 27.0]

def frame(t):
    fr = F()
    # camera: punch-in at scene start + shake on hits
    z = 1.0; dx = dy = 0
    for (a, b, fn) in SCENES:
        if a <= t < b: z = 1 + 0.05 * (1 - eo((t - a) / 0.35))
    for h in SHAKES:
        k = clip(1 - (t - h) / 0.25) if t >= h else 0
        dx += math.sin(t * 97) * 14 * k; dy += math.cos(t * 83) * 10 * k
    for ctx in (fr.c, fr.gc):
        ctx.translate(W / 2 + dx, H / 2 + dy); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2)
    fr.c.set_source_surface(BG, 0, 0); fr.c.paint()
    endfade = clip((t - 30.5) / 0.8)  # scene content dims to black
    fr.c.set_source_surface(WM, 0, 0); fr.c.paint_with_alpha(1 - endfade)
    for (a, b, fn) in SCENES:
        if a <= t < b or (fn is S6 and t >= 30.5):
            fn(fr, min(t, 30.49) if fn is S6 else t)
    if endfade > 0:
        for ctx in (fr.c, fr.gc):
            ctx.save(); ctx.identity_matrix(); ctx.set_operator(cairo.OPERATOR_OVER)
            ctx.set_source_rgba(0, 0, 0, endfade); ctx.paint(); ctx.restore()
    if t >= 30.9: S7(fr, t)
    fr.s.flush(); fr.g.flush()
    img = np.ndarray((H, W, 4), np.uint8, fr.s.get_data())[..., :3].copy()
    gim = np.ndarray((H, W, 4), np.uint8, fr.g.get_data())[..., :3]
    sm = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g1 = cv2.GaussianBlur(sm, (0, 0), 4)
    gs = cv2.resize(gim, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g2 = cv2.GaussianBlur(gs, (0, 0), 7)
    glow = cv2.addWeighted(g1, 0.4, g2, 1.15, 0)
    out = cv2.add(img, cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR))
    fin = clip((t - 35.0) / 1.0)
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
