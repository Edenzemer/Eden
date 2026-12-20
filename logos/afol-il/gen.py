"""Generate AFOL-IL concept SVGs. Letters are built from grid cells (bricks) with studs on exposed tops."""
import os
OUT = os.path.dirname(os.path.abspath(__file__))
INK = "#1D1D1B"
R, Y, B, G, IL = "#E3342F", "#FFB400", "#1E63C6", "#2BA84A", "#0038B8"

# letters on a cell grid, height 5 cells; each = (width, [(x,y,w,h), ...])
FONT = {
    "A": (4, [(1, 0, 2, 1), (0, 1, 1, 4), (3, 1, 1, 4), (1, 2, 2, 1)]),
    "F": (3, [(0, 0, 3, 1), (0, 1, 1, 4), (1, 2, 1, 1)]),
    "O": (4, [(1, 0, 2, 1), (1, 4, 2, 1), (0, 1, 1, 3), (3, 1, 1, 3)]),
    "L": (3, [(0, 0, 1, 5), (1, 4, 2, 1)]),
    "-": (2, [(0, 2, 2, 1)]),
    "I": (1, [(0, 0, 1, 5)]),
}
GAP = 0.8


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def letter(ch, x0, y0, c, fill, studs=True):
    w, rects = FONT[ch]
    cells = set()
    for (x, y, rw, rh) in rects:
        for i in range(rw):
            for j in range(rh):
                cells.add((x + i, y + j))
    out = []
    for (x, y, rw, rh) in rects:
        out.append(f'<rect x="{f(x0 + x * c)}" y="{f(y0 + y * c)}" width="{f(rw * c)}" height="{f(rh * c)}" fill="{fill}"/>')
    if studs:
        sw, sh = c * 0.5, c * 0.28
        for (x, y) in sorted(cells):
            if y == min(yy for (xx, yy) in cells if xx == x):
                out.append(f'<rect x="{f(x0 + x * c + (c - sw) / 2)}" y="{f(y0 + y * c - sh)}" width="{f(sw)}" '
                           f'height="{f(sh + c * 0.2)}" rx="{f(c * 0.1)}" fill="{fill}"/>')
    return out


def word_width(text, c):
    return sum(FONT[ch][0] for ch in text) * c + (len(text) - 1) * GAP * c


def wordmark(text, x0, y0, c, fills, studs=True):
    out, x = [], x0
    for ch, fill in zip(text, fills):
        out += letter(ch, x, y0, c, fill, studs)
        x += FONT[ch][0] * c + GAP * c
    return out


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" width="{f(w)}" height="{f(h)}">'
            + "".join(body) + "</svg>\n")


def save(name, s):
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(s)


TEXT = "AFOL-IL"


def concept_a(color, dark=False):
    # A — Brick type: the wordmark itself is built from bricks
    fills = [R, Y, B, G, INK, IL, IL] if color else [INK] * 7
    if dark:
        fills = [R, Y, "#3B82F0", G, "#FFFFFF", "#FFFFFF", "#FFFFFF"]
    c = 30
    ww = word_width(TEXT, c)
    pad = 20
    h = 5 * c + c * 0.28 + 2 * pad
    lock = svg(ww + 2 * pad, 256, wordmark(TEXT, pad, (256 - 5 * c) / 2 + c * 0.14, c, fills))
    # symbol: the brick-built A on 256
    cs = 44
    sym = svg(256, 256, letter("A", (256 - 3 * cs) / 2, (256 - 5 * cs) / 2 + cs * 0.14, cs, R if color else INK))
    return sym, lock


def brick(x, y, w, h, nstud, fill, stud_fill=None, sw=None, sh=None):
    stud_fill = stud_fill or fill
    sw = sw or w / nstud * 0.62
    sh = sh or h * 0.22
    out = []
    pitch = w / nstud
    for i in range(nstud):
        cx = x + pitch * (i + 0.5)
        out.append(f'<rect x="{f(cx - sw / 2)}" y="{f(y - sh)}" width="{f(sw)}" height="{f(sh + 8)}" rx="{f(sw * 0.14)}" fill="{stud_fill}"/>')
    out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(h * 0.09)}" fill="{fill}"/>')
    return out


def concept_b(color):
    # B — One brick: a 2x4 brick with AFOL-IL cut out of it (evolution of the user's #2)
    body = R if color else INK
    knock = "#FFFFFF"
    c = 12
    ww = word_width(TEXT, c)
    bw, bh = ww + 2 * 30, 5 * c + 2 * 26
    W = bw + 24
    y = (256 - bh) / 2 + 10
    parts = brick(12, y, bw, bh, 4, body)
    parts += wordmark(TEXT, 12 + 30, y + 26, c, [knock] * 7, studs=False)
    lock = svg(W, 256, parts)
    # icon: the same brick with the full name, fitted to a square canvas
    cs = 8
    iw = word_width(TEXT, cs)
    bw2, bh2 = iw + 2 * 16, 5 * cs + 2 * 20
    x2, y2 = (256 - bw2) / 2, (256 - bh2) / 2 + 8
    parts_s = brick(x2, y2, bw2, bh2, 4, body)
    parts_s += wordmark(TEXT, x2 + 16, y2 + 20, cs, [knock] * 7, studs=False)
    sym = svg(256, 256, parts_s)
    return sym, lock


def stack_a(x0, y0, u, rh, gap, fills):
    rows = [[(3, 7)], [(2, 4.5), (5.5, 8)], [(1, 9)], [(0, 4), (6, 10)]]
    out = []
    # studs on the top brick only
    sw, sh = u * 0.9, rh * 0.3
    for cxu in (4, 6):
        cx = x0 + cxu * u
        out.append(f'<rect x="{f(cx - sw / 2)}" y="{f(y0 - sh)}" width="{f(sw)}" height="{f(sh + 6)}" rx="{f(sw * 0.15)}" fill="{fills[0]}"/>')
    for r, segs in enumerate(rows):
        y = y0 + r * (rh + gap)
        for (a, b) in segs:
            out.append(f'<rect x="{f(x0 + a * u)}" y="{f(y)}" width="{f((b - a) * u)}" height="{f(rh)}" rx="{f(rh * 0.1)}" fill="{fills[r]}"/>')
    return out


def concept_c(color, dark=False):
    # C — Stacked A: four rows of bricks stack into an A
    fills = [Y, R, B, G] if color else [INK] * 4
    u, rh, gap = 24, 40, 6
    sym = svg(256, 256, stack_a(8, 45, u, rh, gap, fills))
    # lockup: symbol + wordmark
    k = 0.62
    su, srh, sgap = u * k, rh * k, gap * k
    sym_h = 4 * srh + 3 * sgap
    parts = stack_a(10, (256 - sym_h) / 2 + 4, su, srh, sgap, fills)
    c = 20
    wx = 10 + 10 * su + 34
    wf = [R, Y, B, G, INK, IL, IL] if color else [INK] * 7
    if dark:
        wf = ["#FFFFFF"] * 5 + [Y, Y]
    parts += wordmark(TEXT, wx, (256 - 5 * c) / 2 + c * 0.14, c, wf)
    lock = svg(wx + word_width(TEXT, c) + 10, 256, parts)
    return sym, lock


def concept_c_stacked(color):
    # C stacked: the big stacked A on top, the full name under it
    fills = [Y, R, B, G] if color else [INK] * 4
    wf = [R, Y, B, G, INK, IL, IL] if color else [INK] * 7
    c, pad = 20, 10
    ww = word_width(TEXT, c)
    u, rh, gap = 30, 50, 7.5
    sx = pad + (ww - 10 * u) / 2
    y0 = pad + rh * 0.3
    parts = stack_a(sx, y0, u, rh, gap, fills)
    wy = y0 + 4 * rh + 3 * gap + 40 + c * 0.28
    parts += wordmark(TEXT, pad, wy, c, wf)
    return svg(ww + 2 * pad, wy + 5 * c, parts)


for key, fn in (("a", concept_a), ("b", concept_b), ("c", concept_c)):
    for color in (False, True):
        sym, lock = fn(color)
        sfx = "-color" if color else ""
        save(f"{key}-symbol{sfx}.svg", sym)
        save(f"{key}-lockup{sfx}.svg", lock)
for key, fn in (("a", concept_a), ("c", concept_c)):
    save(f"{key}-lockup-dark.svg", fn(True, dark=True)[1])
save("c-stacked.svg", concept_c_stacked(False))
save("c-stacked-color.svg", concept_c_stacked(True))
print("ok")
