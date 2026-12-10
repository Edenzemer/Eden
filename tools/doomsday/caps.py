"""Karaoke captions v3: fixed lines of 1-3 words that break at every pause (never repeat a word),
word times = forced alignment trimmed to real voiced audio, active word in Doom green."""
import json, math, sys, numpy as np
W = "/tmp/claude-0/s/198982056563/scratchpad/work/"
P = json.load(open(W + "phrases.json")); A = json.load(open(W + "aligned.json"))
DB = np.load(W + "db.npy")            # 10ms RMS dB of the voice track
THR, GAP_MERGE, PAUSE = -40, .12, .25
GREEN, WHITE = "&H5AFF3C&", "&HFFFFFF&"

# voiced islands (gaps < GAP_MERGE merged)
v = DB > THR; isl = []; k = 0
while k < len(v):
    if v[k]:
        j = k
        while j < len(v) and v[j]: j += 1
        isl.append([k / 100, j / 100]); k = j
    else: k += 1
mi = []
for a, b in isl:
    if mi and a - mi[-1][1] < GAP_MERGE: mi[-1][1] = b
    else: mi.append([a, b])
isl = [x for x in mi if x[1] - x[0] >= .05]

def runs_of(a, b, thr, merge):
    i0, i1 = int(a * 100), int(b * 100); vv = DB[i0:i1] > thr; out = []; k = 0
    while k < len(vv):
        if vv[k]:
            j = k
            while j < len(vv) and vv[j]: j += 1
            out.append([(i0 + k) / 100, (i0 + j) / 100]); k = j
        else: k += 1
    m = []
    for x, y in out:
        if m and x - m[-1][1] < merge: m[-1][1] = y
        else: m.append([x, y])
    return [x for x in m if x[1] - x[0] >= .04]
def trim(a, b, w):
    """keep only the part of the word that has sound"""
    if any(c.isdigit() for c in w):                 # numbers are said slowly: trim edges only
        r = runs_of(a, b, -40, .6)
        return (r[0][0], r[-1][1]) if r else None
    r = runs_of(a, b, -36, .12)
    return tuple(r[0]) if r else None

words = []
for p, al in zip(P, A):
    for k, (t, x) in enumerate(zip(p, al)):
        w = t[0].strip()
        if w == "זה?" and t[1] < 40: w = "זה"          # "צריך את זה" is not a question
        s, e = (x[1], x[2]) if abs(x[1] - t[1]) <= .5 and abs(x[2] - t[2]) <= 1 else (t[1], t[2])
        words.append([w, s, e, k == len(p) - 1])
# monotonic order
for i in range(1, len(words)):
    if words[i][1] < words[i - 1][2] - .02:
        words[i][1] = max(words[i][1], words[i - 1][2])
        if words[i][2] <= words[i][1]: words[i][2] = words[i][1] + .15
# trim to voiced audio
for i, wd in enumerate(words):
    r = trim(wd[1], wd[2], wd[0])
    if r: wd[1], wd[2] = r
for i in range(1, len(words)):
    if words[i][1] < words[i - 1][2]: words[i - 1][2] = words[i][1]
# checked by ear (user): "...של סט שאני" (pause) "מחכה לו"
for i, wd in enumerate(words):
    if wd[0] == "מחכה" and wd[1] < 5:
        words[i - 1][2] = 2.98; wd[1], wd[2] = 3.36, 3.84
        break

# runs of continuous speech (break at pause or sentence end), then balanced chunks of <=3
def hasnum(w): return any(c.isdigit() for c in w)
NAMES = {("איירון", "מן"), ("מן", "MK3"), ("דוקטור", "דום"), ("דוקטור", "דום?"), ("הלורד", "דום")}
def glue(a, b):   # words that must stay on the same line
    if (a[0], b[0]) in NAMES: return True
    return hasnum(a[0]) and not a[3] and a[0] != "MK3" and not hasnum(b[0])
runs, cur = [], []
for i, wd in enumerate(words):
    glued = cur and glue(cur[-1], wd)
    if cur and not glued and (wd[1] - cur[-1][2] > PAUSE or cur[-1][3]): runs.append(cur); cur = []
    cur.append(wd)
if cur: runs.append(cur)
def tokens(r):
    out = [[r[0]]]
    for a, b in zip(r, r[1:]):
        if glue(a, b): out[-1].append(b)
        else: out.append([b])
    return out
def split_run(r):
    tk = tokens(r); n = len(tk); best = {}
    def cap(g): return max(3, max(len(t) for t in g) + (1 if len(g) > 1 else 0)) if any(len(t) > 1 for t in g) else 3
    import functools
    @functools.lru_cache(None)
    def f(i):
        if i == n: return (0, 0, ())
        res = None
        for j in range(i + 1, n + 1):
            g = tk[i:j]; nw = sum(len(t) for t in g)
            if nw > cap(g): break
            c = f(j); cand = (c[0] + 1, c[1] + (nw - 2.5) ** 2 - (.01 * nw if i == 0 else 0), ((i, j),) + c[2])
            if res is None or cand[:2] < res[:2]: res = cand
        return res
    return [[w for t in tk[a:b] for w in t] for a, b in f(0)[2]]
lines = [l for r in runs for l in split_run(r)]

def ts(t): t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ev = []
for li, line in enumerate(lines):
    nxt = lines[li + 1][0][1] if li + 1 < len(lines) else 1e9
    for k, (w, s, e, _) in enumerate(line):
        st = s
        en = line[k + 1][1] if k + 1 < len(line) else min(e + .06, nxt)
        if en - st < .03: continue
        txt = " ".join(f"{{\\c{GREEN if j == k else WHITE}}}{x[0]}" for j, x in enumerate(line))
        ev.append((st, en, "‏" + txt))
ev.sort()
for i in range(len(ev) - 1):
    if ev[i][1] > ev[i + 1][0]: ev[i] = (ev[i][0], ev[i + 1][0], ev[i][2])
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Heebo Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,3,2,70,70,290,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(hdr)
    for s, e, t in ev: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Main,,0,0,0,,{t}\n")
print(len(lines), "lines", len(ev), "events")
for l in lines: print(f"{l[0][1]:6.2f}-{l[-1][2]:6.2f}", " ".join(x[0] for x in l))
