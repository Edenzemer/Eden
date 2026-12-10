"""Karaoke captions (lego-store-tour rules): Heebo Black 96, spoken word yellow, one line <=3 words, MarginV 360."""
import json, math, sys
W = "/tmp/claude-0/s/198982056563/scratchpad/work/"
P = json.load(open(W + "phrases.json")); A = json.load(open(W + "aligned.json"))
sp = json.load(open(W + "speech.json"))
GOLD, WHITE = "&H5AFF3C&", "&HFFFFFF&"  # active word: Doom green
FIX = {"MK3": "MK3", "ל-38": "ל-38"}
ph = []
for p, a in zip(P, A):
    o = []; prev = -1
    for t, x in zip(p, a):
        w, s, e = t[0], t[1], t[2]
        if abs(x[1] - s) <= .5 and abs(x[2] - e) <= 1 and x[1] >= prev - .05: s, e = x[1], x[2]
        w = w.strip(); prev = e
        if w == "זה?" and s < 40: w = "זה"   # "צריך את זה" is a statement
        o.append([FIX.get(w, w), s, e])
    ph.append(o)
# keep global word order: if an aligned word starts before the previous one ended, use the transcription timing
flat = [(t, o) for m, pm in zip(ph, P) for t, o in zip(m, pm)]
for i in range(1, len(flat)):
    t, o = flat[i]; pt = flat[i - 1][0]
    if t[1] < pt[2] - .02:
        t[1], t[2] = max(o[1], pt[2]), max(o[2], pt[2] + .15)
for m in ph:
    for k, t in enumerate(m):
        if t[2] <= t[1]: t[2] = t[1] + .2
        if k + 1 < len(m) and t[2] > m[k + 1][1]: t[2] = m[k + 1][1]
mg = []
for a, b in sp:
    if mg and a - mg[-1][1] < .35: mg[-1][1] = b
    else: mg.append([a, b])
def in_sp(t):
    for x, y in mg:
        if x - .05 <= t <= y + .05: return (x, y)
# merge single-word phrases with the next close one
merged = []; i = 0
while i < len(ph):
    m = ph[i]
    if len(m) == 1 and i + 1 < len(ph) and ph[i + 1][0][1] - m[0][2] < .7: merged.append(m + ph[i + 1]); i += 2
    else: merged.append(m); i += 1
def chunks(m):
    n = len(m); g = math.ceil(n / 3); base, ex = divmod(n, g); out = []; i = 0
    for k in range(g):
        sz = base + (1 if k < ex else 0); out.append(m[i:i + sz]); i += sz
    return out
def ts(t): t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
import numpy as np
DB = np.load(W + "db.npy")
def voiced(a, b, thr=-41, min_sil=.2):
    """split [a,b] into parts with sound; drop silent runs >= min_sil"""
    i0, i1 = int(a * 100), int(b * 100)
    if i1 <= i0: return []
    v = np.convolve(DB[i0:i1] > thr, np.ones(5) / 5, "same") > 0
    out = []; k = 0; n = len(v)
    while k < n:
        if v[k]:
            j = k
            while j < n and v[j]: j += 1
            out.append([i0 + k, i0 + j]); k = j
        else: k += 1
    merged = []
    for x, y in out:
        if merged and (x - merged[-1][1]) / 100 < min_sil: merged[-1][1] = y
        else: merged.append([x, y])
    res = [((x if x != i0 else i0) / 100, min(b, y / 100 + .04)) for x, y in merged]
    if res: res[0] = (a if res[0][0] - a < min_sil else res[0][0], res[0][1])
    if res: res[-1] = (res[-1][0], b if b - res[-1][1] < min_sil else res[-1][1])
    return [(x, y) for x, y in res if y - x >= .06]
ev = []
lines = [l for m in merged for l in chunks(m)]
GAP = .22
for li, line in enumerate(lines):
    for k, (w, a, b) in enumerate(line):
        iv = in_sp(a) or in_sp(b)
        end = b + .04
        if iv: end = min(end, iv[1] + .04)
        nxt = line[k + 1][1] if k + 1 < len(line) else (lines[li + 1][0][1] if li + 1 < len(lines) else 1e9)
        if nxt - b < GAP: end = nxt          # continuous speech: hold until next word
        end = min(end, nxt)
        if end - a < .03: continue
        for (ca, cb) in voiced(a, end):
            txt = " ".join(f"{{\\c{GOLD if j == k else WHITE}}}{x[0]}" for j, x in enumerate(line[:k + 1]))
            ev.append((ca, cb, "\u200f" + txt))
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Heebo Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,3,2,70,70,200,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev.sort()
for i in range(len(ev) - 1):
    if ev[i][1] > ev[i + 1][0]: ev[i] = (ev[i][0], ev[i + 1][0], ev[i][2])
ev = [e for e in ev if e[1] - e[0] >= .03]
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(hdr)
    for s, e, t in ev: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Main,,0,0,0,,{t}\n")
print(len(lines), "lines", len(ev), "events")
for l in lines: print(round(l[0][1], 2), " ".join(x[0] for x in l))
