"""Avengers: Doomsday style overlays (grungy silver metal, etched runes, green glow/lightning).
Usage: gfx.py preview T1 T2 ... -> png stills ; gfx.py render -> raw RGBA frames to stdout (30fps)."""
import sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS, DUR = 1080, 1920, 30, 90.95
F_OSW = "/root/.fonts/oswald-700.ttf"; F_OSW6 = "/root/.fonts/oswald-600.ttf"
F_HEB = "/root/.fonts/heebo-hebrew-900.ttf"
GREEN = (70, 255, 110); GREEN_D = (20, 140, 50)
rng = np.random.default_rng(3)

def font(p, s): return ImageFont.truetype(p, s)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_back(x):
    x = min(max(x, 0), 1); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- textures
def grunge(w, h, seed):
    r = np.random.default_rng(seed)
    n = np.zeros((h, w), np.float32)
    for sc, a in [(4, .5), (16, .3), (64, .2)]:
        small = r.random((h // sc + 2, w // sc + 2)).astype(np.float32)
        n += a * np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    # brushed streaks
    streak = r.random((h, 1)).astype(np.float32)
    streak = np.array(Image.fromarray((streak * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255
    return n * .75 + streak * .25

def runes(w, h, seed, alpha=28):
    r = random.Random(seed); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for _ in range(int(w * h / 5200)):
        x, y = r.uniform(0, w), r.uniform(0, h); s = r.uniform(7, 15)
        for _ in range(r.randint(2, 4)):
            a = r.choice([0, 45, 90, 135, 60, 120]) * math.pi / 180
            x2, y2 = x + s * math.cos(a), y + s * math.sin(a)
            d.line([(x, y), (x2, y2)], fill=alpha, width=2); x, y = x2, y2
    return im

def chamfer(w, h, c):
    return [(c, 0), (w, 0), (w, h - c), (w - c, h), (0, h), (0, c)]

# ---------- text
def text_mask(txt, f, spacing=0):
    if spacing:
        ws = [f.getbbox(ch)[2] for ch in txt]; tw = sum(ws) + spacing * (len(txt) - 1)
        asc, desc = f.getmetrics(); m = Image.new("L", (int(tw) + 4, asc + desc + 4), 0); d = ImageDraw.Draw(m); x = 2
        for ch, cw in zip(txt, ws): d.text((x, 2), ch, font=f, fill=255); x += cw + spacing
    else:
        bb = f.getbbox(txt, direction="rtl" if any("֐" <= c <= "׿" for c in txt) else None)
        asc, desc = f.getmetrics()
        m = Image.new("L", (bb[2] + 8, asc + desc + 8), 0)
        ImageDraw.Draw(m).text((4, 4), txt, font=f, fill=255, direction="rtl" if any("֐" <= c <= "׿" for c in txt) else None)
    return m.crop(m.getbbox() or (0, 0, 1, 1))

def metal_text(mask, seed=1, glow=True):
    w, h = mask.size; pad = 26
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    M = Image.new("L", out.size, 0); M.paste(mask, (pad, pad))
    if glow:
        g = M.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v * 1.3)))
        out.paste(Image.new("RGBA", out.size, GREEN + (0,)), (0, 0)); out.putalpha(g.point(lambda v: int(v * .55)))
    # dark outline
    edge = M.filter(ImageFilter.MaxFilter(5))
    ol = Image.new("RGBA", out.size, (8, 14, 10, 255)); ol.putalpha(edge); out = Image.alpha_composite(out, ol)
    # silver gradient + grunge
    y = np.linspace(0, 1, out.size[1])[:, None]
    stops = np.interp(y, [0, .38, .5, .56, .8, 1], [250, 205, 120, 175, 235, 150])
    g = grunge(out.size[0], out.size[1], seed)
    val = np.clip(stops * (0.82 + 0.3 * g), 0, 255)
    rgb = np.stack([val * .96, val, val * .97], -1).astype(np.uint8)
    face = Image.fromarray(rgb, "RGB").convert("RGBA"); face.putalpha(M)
    return Image.alpha_composite(out, face)

def green_text(mask):
    w, h = mask.size; pad = 14
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    M = Image.new("L", out.size, 0); M.paste(mask, (pad, pad))
    gl = Image.new("RGBA", out.size, GREEN + (0,)); gl.putalpha(M.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .8)))
    core = Image.new("RGBA", out.size, (190, 255, 200, 0)); core.putalpha(M)
    return Image.alpha_composite(gl, core)

# ---------- panel
class Panel:
    def __init__(self, w, h, big, small, seed=1, count=None, unit=None):
        self.w, self.h, self.big, self.small, self.seed, self.count, self.unit = w, h, big, small, seed, count, unit
        self.bg = self.make_bg(); self.cache = {}
        self.small_im = green_text(text_mask(small, font(F_OSW6, self.small_size), spacing=6)) if small else None
        self.unit_im = metal_text(text_mask(unit, font(F_HEB, 64)), seed + 5) if unit else None
    def make_bg(self):
        w, h, P = self.w, self.h, 40; c = 26
        im = Image.new("RGBA", (w + 2 * P, h + 2 * P), (0, 0, 0, 0))
        shape = Image.new("L", im.size, 0); ImageDraw.Draw(shape).polygon([(x + P, y + P) for x, y in chamfer(w, h, c)], fill=255)
        # outer green glow + shadow
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(shape.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .7)))
        gl = Image.new("RGBA", im.size, GREEN + (0,)); gl.putalpha(shape.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .55)))
        im = Image.alpha_composite(sh, gl)
        # gunmetal fill
        g = grunge(im.size[0], im.size[1], self.seed)
        y = np.linspace(0, 1, im.size[1])[:, None]
        base = np.interp(y, [0, .5, 1], [46, 26, 16]) * (0.75 + 0.5 * g)
        rgb = np.stack([base * .92, base * 1.05, base * .95], -1)
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        fill = Image.fromarray(rgb, "RGB").convert("RGBA")
        rn = runes(im.size[0], im.size[1], self.seed)
        etch = Image.new("RGBA", im.size, (120, 200, 130, 0)); etch.putalpha(rn)
        fill = Image.alpha_composite(fill, etch); fill.putalpha(shape)
        im = Image.alpha_composite(im, fill)
        # inner vignette
        vig = Image.new("RGBA", im.size, (0, 0, 0, 0)); inner = shape.filter(ImageFilter.MinFilter(31)).filter(ImageFilter.GaussianBlur(18))
        vig.putalpha(ImageChops.subtract(shape, inner).point(lambda v: int(v * .5))); im = Image.alpha_composite(im, vig)
        # silver border
        d = ImageDraw.Draw(im); pts = [(x + P, y + P) for x, y in chamfer(w, h, c)]
        d.line(pts + [pts[0]], fill=(170, 180, 175, 235), width=3)
        d.line([(P + c + 6, P + 5), (P + w - 6, P + 5)], fill=(235, 240, 238, 120), width=1)
        # green energy edge on the right (Hebrew reading side) + bottom glow line
        bar = Image.new("L", im.size, 0); bd = ImageDraw.Draw(bar)
        bd.polygon([(P + w - 12, P + 4), (P + w - 4, P + 4), (P + w - 4, P + h - c - 2), (P + w - 12, P + h - c - 8)], fill=255)
        cx = P + w / 2; bd.line([(cx - w * .32, P + h - 6), (cx + w * .32, P + h - 6)], fill=255, width=3)
        barg = Image.new("RGBA", im.size, GREEN + (0,)); barg.putalpha(bar.filter(ImageFilter.GaussianBlur(9)))
        im = Image.alpha_composite(im, barg)
        core = Image.new("RGBA", im.size, (210, 255, 215, 0)); core.putalpha(bar); im = Image.alpha_composite(im, core)
        self.P = P; return im
    def big_im(self, txt):
        if txt not in self.cache:
            f = font(F_HEB if any("֐" <= ch <= "׿" for ch in txt) else F_OSW, self.big_size)
            self.cache[txt] = metal_text(text_mask(txt, f), self.seed)
        return self.cache[txt]
    big_size = 104
    small_size = 34
    def frame(self, lt, sweep=True):
        """lt: seconds since entrance"""
        im = self.bg.copy(); P = self.P
        txt = self.big
        if self.count is not None:
            v = int(round(self.count * ease((lt - .15) / .9))); txt = self.big.replace("#", f"{v}")
        b = self.big_im(txt)
        parts = [b] + ([self.unit_im] if self.unit_im else [])
        tw = sum(p.size[0] for p in parts) - 30 * (len(parts) - 1)
        x = P + (self.w - tw) // 2; yc = P + int(self.h * (.40 if self.small else .5))
        # Hebrew unit goes to the left of the number? number reads first (right) in RTL -> unit on the left
        order = ([self.unit_im] if self.unit_im else []) + [b]
        for p in order:
            im.alpha_composite(p, (int(x), int(yc - p.size[1] / 2 + (8 if p is self.unit_im else 0)))); x += p.size[0] - 30
        if self.small_im:
            s = self.small_im; im.alpha_composite(s, (P + (self.w - s.size[0]) // 2, P + int(self.h * .745) - s.size[1] // 2))
        if sweep and .12 < lt < .75:   # light sweep across metal
            k = (lt - .12) / .63; sx = -200 + k * (im.size[0] + 400)
            band = Image.new("L", im.size, 0); bd = ImageDraw.Draw(band)
            bd.polygon([(sx, 0), (sx + 70, 0), (sx - 30, im.size[1]), (sx - 100, im.size[1])], fill=110)
            band = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(14)), im.getchannel("A"))
            wl = Image.new("RGBA", im.size, (225, 255, 230, 0)); wl.putalpha(band); im = Image.alpha_composite(im, wl)
        return im

def lightning(w, h, seed, t):
    """green magic crackle around a rect, fades over ~.45s"""
    if t < 0 or t > .45: return None
    r = random.Random(seed * 100 + int(t * 30))
    im = Image.new("L", (w + 160, h + 160), 0); d = ImageDraw.Draw(im)
    per = [(80, 80), (80 + w, 80), (80 + w, 80 + h), (80, 80 + h)]
    for _ in range(5):
        k = r.randrange(4); a, b = per[k], per[(k + 1) % 4]; u = r.random()
        x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; pts = [(x, y)]
        ang = r.uniform(0, 2 * math.pi)
        for _ in range(r.randint(4, 8)):
            ang += r.uniform(-1, 1); x += 18 * math.cos(ang); y += 18 * math.sin(ang); pts.append((x, y))
        d.line(pts, fill=255, width=2)
    fade = 1 - t / .45
    out = Image.new("RGBA", im.size, GREEN + (0,)); out.putalpha(im.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(min(255, v * 2.2) * fade)))
    core = Image.new("RGBA", im.size, (230, 255, 235, 0)); core.putalpha(im.point(lambda v: int(v * fade))); return Image.alpha_composite(out, core)

def brackets(canvas, rect, lt, out_a):
    """HUD lock: silver corners with green glow close onto rect"""
    x0, y0, x1, y1 = rect; k = ease_back(lt / .4); a = min(1, lt / .2) * out_a
    if a <= 0: return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; s = 1.22 - .22 * k
    X0, X1 = cx + (x0 - cx) * s, cx + (x1 - cx) * s; Y0, Y1 = cy + (y0 - cy) * s, cy + (y1 - cy) * s
    L = 80; layer = Image.new("L", (W, H), 0); d = ImageDraw.Draw(layer)
    for (px, py, dx, dy) in [(X0, Y0, 1, 1), (X1, Y0, -1, 1), (X0, Y1, 1, -1), (X1, Y1, -1, -1)]:
        d.line([(px, py + dy * L), (px, py), (px + dx * L, py)], fill=255, width=7, joint="curve")
        d.line([(px + dx * 14, py + dy * 22), (px + dx * 14, py + dy * 14), (px + dx * 22, py + dy * 14)], fill=150, width=3)
    # tick marks centre edges
    for (px, py, ex, ey) in [((X0 + X1) / 2, Y0, 0, 1), ((X0 + X1) / 2, Y1, 0, -1), (X0, (Y0 + Y1) / 2, 1, 0), (X1, (Y0 + Y1) / 2, -1, 0)]:
        d.line([(px, py), (px + ex * 22, py + ey * 22)], fill=200, width=3)
    bb = (int(X0) - 40, int(Y0) - 40, int(X1) + 40, int(Y1) + 40)
    sub = layer.crop(bb)
    g = Image.new("RGBA", sub.size, GREEN + (0,)); g.putalpha(sub.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(min(255, v * 1.6) * a)))
    c = Image.new("RGBA", sub.size, (225, 235, 230, 0)); c.putalpha(sub.point(lambda v: int(v * a)))
    canvas.alpha_composite(Image.alpha_composite(g, c), (bb[0], bb[1]))

def place(canvas, pim, cx, cy, lt, life):
    """entrance: drop-in scale with back ease + fade, exit fade/scale"""
    t_in = lt; t_out = life - lt
    a = min(1, t_in / .18) * min(1, max(0, t_out / .28))
    sc = (1.18 - .18 * ease_back(t_in / .38)) * (1 + .05 * (1 - min(1, t_out / .28)))
    if a <= 0: return
    im = pim if abs(sc - 1) < .002 else pim.resize((int(pim.size[0] * sc), int(pim.size[1] * sc)), Image.BICUBIC)
    if a < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    canvas.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))
    lg = lightning(pim.size[0] - 80, pim.size[1] - 80, int(cx + cy), t_in - .05)
    if lg is not None:
        canvas.alpha_composite(lg, (int(cx - lg.size[0] / 2), int(cy - lg.size[1] / 2)))

def line_connect(canvas, p0, p1, a):
    if a <= 0: return
    L = Image.new("L", (W, H), 0); ImageDraw.Draw(L).line([p0, p1], fill=255, width=3)
    x0, x1 = sorted([p0[0], p1[0]]); y0, y1 = sorted([p0[1], p1[1]]); bb = (int(x0) - 20, int(y0) - 20, int(x1) + 20, int(y1) + 20)
    s = L.crop(bb); g = Image.new("RGBA", s.size, GREEN + (0,)); g.putalpha(s.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(min(255, v * 2) * a)))
    c = Image.new("RGBA", s.size, (220, 255, 225, 0)); c.putalpha(s.point(lambda v: int(v * a))); canvas.alpha_composite(Image.alpha_composite(g, c), (bb[0], bb[1]))

# ---------- timeline
Panel.small_size = 28
TAG = Panel(520, 150, "DOCTOR DOOM", "MARVEL  :  67021", seed=11); TAG.big_size = 80
D_DATE = Panel(400, 150, "1.3.2027", "RELEASE DATE", seed=21); D_DATE.big_size = 80
D_PCS = Panel(400, 150, "#", "PIECES", seed=22, count=1421); D_PCS.big_size = 80
D_PCS.unit_im = metal_text(text_mask("חלקים", font(F_HEB, 50)), 27)
D_PRICE = Panel(400, 150, "$#", "PRICE", seed=23, count=150); D_PRICE.big_size = 80
H_PAN = Panel(400, 150, "38", "HEIGHT", seed=31); W_PAN = Panel(400, 150, "17", "WIDTH", seed=32)
for p in (H_PAN, W_PAN): p.unit_im = metal_text(text_mask("ס״מ", font(F_HEB, 56)), 33); p.big_size = 84
MINI = Panel(520, 150, "DOCTOR DOOM", "MINIFIGURE", seed=41); MINI.big_size = 80

BOX = (228, 432, 858, 1432); MINIF = (225, 455, 610, 1140)
CX, CY = 540, 318      # one panel at a time, above the set (below TikTok's top bar); captions stay at the bottom
ITEMS = [
    (TAG, CX, CY, 10.00, 17.95),
    (D_DATE, CX, CY, 20.62, 22.02), (D_PCS, CX, CY, 22.02, 25.02), (D_PRICE, CX, CY, 25.02, 26.66),
    (H_PAN, CX, CY, 34.06, 36.48), (W_PAN, CX, CY, 36.48, 40.10),
    (MINI, CX, CY, 61.05, 66.40),
]
LOCKS = [(BOX, 10.10, 11.90, None), (MINIF, 61.15, 63.40, None)]

def render(t):
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); any_ = False
    for rect, s, e, anchor in LOCKS:
        if s <= t < e:
            any_ = True; lt = t - s; oa = min(1, max(0, (e - t) / .28))
            if anchor: line_connect(cv, anchor, ((rect[0] + rect[2]) / 2, rect[1] - 6), min(1, max(0, (lt - .25) / .2)) * oa)
            brackets(cv, rect, lt, oa)
    for p, cx, cy, s, e in ITEMS:
        if s <= t < e:
            any_ = True; place(cv, p.frame(t - s), cx, cy, t - s, e - s)
    return cv if any_ else None

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for ts in sys.argv[2:]:
            im = render(float(ts)) or Image.new("RGBA", (W, H)); im.save(f"/tmp/claude-0/s/198982056563/scratchpad/work/ov_{ts}.png")
    else:
        blank = bytes(W * H * 4); n = int(round(DUR * FPS)); out = sys.stdout.buffer
        for i in range(n):
            im = render(i / FPS); out.write(blank if im is None else im.tobytes())
