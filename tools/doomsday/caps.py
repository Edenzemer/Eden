"""Usage: WORK=<dir> python3 caps.py out.ass   (per-video fixes: search "manual fix" / "פוזה")
Karaoke captions v3: fixed lines of 1-3 words that break at every pause (never repeat a word),
word times = forced alignment trimmed to real voiced audio, active word in Doom green."""
import json, math, sys, numpy as np
import os
W = os.environ.get("WORK", "work").rstrip("/") + "/"   # folder with phrases.json, aligned.json, db.npy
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
        if w == "זו" and 51 < t[1] < 53: w = "פוזה"     # "וגם פה פוזה אחרת עם הידיים"
        words.append({"w": w, "ws": t[1], "we": t[2], "as": x[1], "ae": x[2], "end": k == len(p) - 1})

# 1) speech islands from the audio itself: voiced runs, joined across short gaps (< .16s = inside a phrase)
ISL = runs_of(0, len(DB) / 100, -40, .16)
ISL = [x for x in ISL if x[1] - x[0] >= .08]
def ov(a, b, c, d): return max(0, min(b, d) - max(a, c))
# the transcription puts a preceding pause at the START of the next word: real start = sound onset after the last pause in its span
for wd in words:
    if any(c.isdigit() for c in wd["w"]):
        wd["as"], wd["ae"] = wd["ws"], wd["we"]            # alignment model can't read digits
        r = [x for x in runs_of(wd["ws"], wd["we"], -40, .16) if x[1] - x[0] >= .1]
        if r: wd["ws"] = wd["as"] = r[0][0]
        continue
    r = runs_of(wd["ws"], wd["we"] + .05, -40, .16)
    if len(r) > 1:
        gaps = [(r[q + 1][0] - r[q][1], q) for q in range(len(r) - 1)]
        if max(gaps)[0] >= .15:
            q = max(q for g, q in gaps if g >= .15); wd["ws"] = r[q + 1][0]
    elif len(r) == 1 and r[0][0] - wd["ws"] >= .15: wd["ws"] = r[0][0]
# 2) global assignment of words to islands (monotonic DP):
#    cost = distance of the word's start (alignment or transcription, whichever is closer) to the island
#         + penalty if an island gets more words than fit (>= .11s per word)
#         + penalty for leaving a real stretch of speech without words
INF = 1e9; N = len(words); J = len(ISL)
def dist(t, j):
    x, y = ISL[j]; return 0 if x - .03 <= t <= y else min(abs(t - x), abs(t - y))
def wcost(i, j):
    wd = words[i]; d = min(dist(wd["as"], j) * (1 if abs(wd["as"] - wd["ws"]) < .7 else 3), dist(wd["ws"], j))
    return d
def fit(n, j):
    L = ISL[j][1] - ISL[j][0]; return 8 * max(0, .11 * n - L)
def skip(j):
    L = ISL[j][1] - ISL[j][0]; return .35 * min(L, 1.0) if L > .15 else 0
# F[i][j]: best cost having placed words[:i] and finished islands[:j]
F = [[INF] * (J + 1) for _ in range(N + 1)]; B = [[None] * (J + 1) for _ in range(N + 1)]
F[0][0] = 0
for j in range(J):
    for i in range(N + 1):
        if F[i][j] >= INF: continue
        c = F[i][j] + skip(j)                      # island j gets no words
        if c < F[i][j + 1]: F[i][j + 1] = c; B[i][j + 1] = (i, j)
        acc = 0
        for k in range(i + 1, min(N, i + 30) + 1):  # words i..k-1 -> island j
            acc += wcost(k - 1, j)
            c = F[i][j] + acc + fit(k - i, j)
            if c < F[k][j + 1]: F[k][j + 1] = c; B[k][j + 1] = (i, j)
i, j = N, J; grp = {}
while j > 0:
    pi, pj = B[i][j]
    for k in range(pi, i): grp[k] = pj
    i, j = pi, pj
for k, wd in enumerate(words): wd["isl"] = grp[k]
# manual fix checked by ear (user): pause after "שאני", "מחכה לו" after it
for k, wd in enumerate(words):
    if wd["w"] == "מחכה" and wd["ws"] < 5:
        j = next(q for q, x in enumerate(ISL) if x[0] >= 3.3)
        for x in words[:k]: x["isl"] = min(x["isl"], j - 1)
        for x in words[k:]: x["isl"] = max(x["isl"], j)
        break
# 3) inside an island choose for every word alignment-start or transcription-start (DP) so no word is shorter than .12s
from itertools import groupby
out = []
for isl, grp_ in groupby(words, key=lambda d: d["isl"]):
    g = list(grp_); a, b = ISL[isl]; n = len(g)
    cands = []
    for k, wd in enumerate(g):
        cs = []
        for c, pen in ((wd["as"], 0), (wd["ws"], .05)):
            cs.append((min(max(c, a), b - .05), pen + (.3 if not (a - .03 <= c <= b) else 0)))
        cands.append(cs)
    cands[0] = [(a, 0)]
    # DP over choices
    best = [dict() for _ in range(n)]
    for ci, (t, p) in enumerate(cands[0]): best[0][ci] = (p, None)
    for k in range(1, n):
        for ci, (t, p) in enumerate(cands[k]):
            opt = None
            for pj, (pc, _) in best[k - 1].items():
                pt = cands[k - 1][pj][0]; d = t - pt
                c = pc + p + (20 * (.12 - d) if d < .12 else 0)
                if opt is None or c < opt[0]: opt = (c, pj)
            best[k][ci] = opt
    last = min(best[n - 1], key=lambda c: best[n - 1][c][0] + (20 * (.12 - (b - cands[n - 1][c][0])) if b - cands[n - 1][c][0] < .12 else 0))
    ch = [0] * n; ch[-1] = last
    for k in range(n - 1, 0, -1): ch[k - 1] = best[k][ch[k]][1]
    st = [cands[k][ch[k]][0] for k in range(n)]
    for k in range(1, n): st[k] = max(st[k], st[k - 1] + .08)
    if n > 1 and st[-1] > b - .1:          # squeeze back inside the island keeping order
        over = st[-1] - (b - .1)
        for k in range(1, n): st[k] -= over * k / (n - 1)
        for k in range(1, n): st[k] = max(st[k], st[k - 1] + .05)
    for k, wd in enumerate(g):
        e = st[k + 1] if k + 1 < n else b
        out.append([wd["w"], st[k], e, wd["end"]])
# a number that ends an island keeps going until the next word if the next island starts with un-worded speech
for k in range(len(out) - 1):
    if any(c.isdigit() for c in out[k][0]):
        nxt = words[k + 1]
        cand = nxt["as"] if abs(nxt["as"] - nxt["ws"]) < .7 else nxt["ws"]
        if cand - out[k + 1][1] > .3: out[k][2] = cand; out[k + 1][1] = cand
words = out

def hasnum(w): return any(c.isdigit() for c in w)
NAMES = {("איירון", "מן"), ("מן", "MK3"), ("דוקטור", "דום"), ("דוקטור", "דום?"), ("הלורד", "דום"), ("פוזה", "אחרת")}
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
Style: Main,Heebo Black,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,3,2,60,60,520,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(hdr)
    for s, e, t in ev: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Main,,0,0,0,,{t}\n")
print(len(lines), "lines", len(ev), "events")
for l in lines: print(f"{l[0][1]:6.2f}-{l[-1][2]:6.2f}", " ".join(x[0] for x in l))
