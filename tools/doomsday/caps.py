"""Karaoke captions (lego-store-tour rules): Heebo Black 96, spoken word yellow, one line <=3 words, MarginV 360."""
import json, math, sys
W = "/tmp/claude-0/s/198982056563/scratchpad/work/"
P = json.load(open(W + "phrases.json")); A = json.load(open(W + "aligned.json"))
sp = json.load(open(W + "speech.json"))
GOLD, WHITE = "&H00D7FF&", "&HFFFFFF&"
FIX = {"MK3": "MK3", "ל-38": "ל-38"}
ph = []
for p, a in zip(P, A):
    o = []; prev = -1
    for t, x in zip(p, a):
        w, s, e = t[0], t[1], t[2]
        if abs(x[1] - s) <= .5 and abs(x[2] - e) <= 1 and x[1] >= prev - .05: s, e = x[1], x[2]
        w = w.replace("?", "?").strip(); prev = e
        o.append([FIX.get(w, w), s, e])
    ph.append(o)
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
ev = []
lines = [l for m in merged for l in chunks(m)]
for li, line in enumerate(lines):
    st = line[0][1]; en = line[-1][2] + .12
    iv = in_sp(line[-1][1])
    if iv: en = min(en, iv[1] + .12)
    if li + 1 < len(lines): en = min(en, lines[li + 1][0][1])
    for k, (w, a, b) in enumerate(line):
        s0 = st if k == 0 else line[k][1]; e0 = line[k + 1][1] if k + 1 < len(line) else en
        if e0 - s0 < .03: continue
        txt = " ".join(f"{{\\c{GOLD if j == k else WHITE}}}{x[0]}" for j, x in enumerate(line))
        ev.append((s0, e0, "‏" + txt))
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Heebo Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,3,2,70,70,360,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(hdr)
    for s, e, t in ev: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Main,,0,0,0,,{t}\n")
print(len(lines), "lines", len(ev), "events")
for l in lines: print(round(l[0][1], 2), " ".join(x[0] for x in l))
