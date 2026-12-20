"""Write the Facebook graphics-kit artboards (.dc.html) for styles A, B, C."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project")

AS = {
    "a_lock": ("/_blob/209f36994897e32cca72efa290cead1b", 784 / 256),
    "a_lock_dark": ("/_blob/d9b6566520f77f2175375a922fdbe564", 784 / 256),
    "a_sym": ("/_blob/21124d619708bd0dbd0ca1f7efcf00b4", 1),
    "b_lock": ("/_blob/77fc262ca8b1f45d4e930683e152b7ff", 381.6 / 256),
    "b_sym": ("/_blob/25dbabaca63d25d4b6f16ad72530e93d", 1),
    "c_lock": ("/_blob/2407f4b3e7d93543c8e7201f84777f71", 698.8 / 256),
    "c_lock_dark": ("/_blob/fb64c531a16e3283be69e2b859f72194", 698.8 / 256),
    "c_stack": ("/_blob/cccc0000000000000000000000000001", 516 / 393.1),
    "c_sym": ("/_blob/845cb9eaf7a45448fdb674845bb14486", 1),
}
BR = {  # face, stud highlight, stud ring
    "R": ("#E3342F", "#F2625D", "#9C1B17"), "Y": ("#FFC72C", "#FFD95E", "#B88A00"),
    "B": ("#1E63C6", "#4C86DA", "#0F3A78"), "G": ("#2BA84A", "#3CC160", "#155F29"),
    "W": ("#F1F3F5", "#FFFFFF", "#B9C2CC"),
}
STYLE = {
    "A": dict(name="אותיות מלבנים", ground="#FAFAF7", stud=("#FFFFFF", "#E4E2DA"), ink="#1D1D1B", soft="#55534E",
              card="#FFFFFF", lock="a_lock", sym="a_sym", sym_bg="#FFFFFF", accent="#E3342F",
              bricks="RYBGRYB"),
    "B": dict(name="לבנה אחת", ground="#FFC72C", stud=("#FFD95E", "#D9A400"), ink="#1D1D1B", soft="#3A3420",
              card="#FFFFFF", lock="b_lock", sym="b_sym", sym_bg="#FFC72C", accent="#E3342F",
              bricks="BGWBGWB"),
    "C": dict(name="ה־A המוערמת", ground="#FAFAF7", stud=("#FFFFFF", "#E4E2DA"), ink="#1D1D1B", soft="#55534E",
              card="#FFFFFF", lock="c_stack", sym="c_sym", sym_bg="#FFFFFF", accent="#E3342F",
              bricks="RYBGRYB"),
}


def plate(st, s):
    hi, ring = st["stud"]
    r = s * 0.25
    return (f"background: radial-gradient(circle at 50% 44%, {hi} 0 {r:.0f}px, {ring} {r:.0f}px {r + 3:.0f}px, transparent {r + 4:.0f}px) "
            f"0 0 / {s}px {s}px, {st['ground']}")


def brick(color, x, y, nw, nh, rot, s):
    face, hi, ring = BR[color]
    r = s * 0.28
    return (f'<div aria-hidden="true" style="position: absolute; left: {x}px; top: {y}px; width: {nw * s}px; height: {nh * s}px; '
            f'border-radius: {s * 0.18:.0f}px; transform: rotate({rot}deg); background: radial-gradient(circle at 50% 44%, {hi} 0 {r:.0f}px, '
            f'{ring} {r:.0f}px {r + 3:.0f}px, transparent {r + 4:.0f}px) 0 0 / {s}px {s}px, {face}; box-shadow: 0 {s * 0.18:.0f}px 0 rgba(0,0,0,.2)"></div>')


def bricks(st, W, H, s, spots):
    cols = st["bricks"]
    return "\n".join(brick(cols[i % len(cols)], int(fx * W), int(fy * H), nw, nh, rot, s)
                     for i, (fx, fy, nw, nh, rot) in enumerate(spots))


def img(key, h, extra=""):
    url, ratio = AS[key]
    return f'<img src="{url}" alt="AFOL-IL" style="display: block; height: {h}px; width: {h * ratio:.0f}px{extra}">'


GAPB = {"a_lock": 49, "a_lock_dark": 49, "b_lock": 62, "c_lock": 69, "c_lock_dark": 69, "c_stack": 0}  # empty space under the art inside each lockup file
SLOGAN = "The Israeli Adult Fans of LEGO"


def logo_dims(key, h):
    lw = round(h * AS[key][1])
    fs = round(lw / 13.2)
    return lw, fs, 14 - round(GAPB[key] * h / 256)


def logo(k, st, h, key=None):
    """The logo with the slogan locked up under it, stretched to the logo's exact width."""
    key = key or st["lock"]
    ink = st["ink"]
    lw, fs, mt = logo_dims(key, h)
    sh = round(fs * 1.25)
    return (f'<div dir="ltr" style="display: flex; flex-direction: column; align-items: center">{img(key, h)}'
            f'<svg width="{lw}" height="{sh}" viewBox="0 0 {lw} {sh}" role="img" aria-label="{SLOGAN}" style="display: block; margin-top: {mt}px">'
            f'<text x="0" y="{round(fs * 0.95)}" textLength="{lw}" lengthAdjust="spacingAndGlyphs" direction="ltr" text-anchor="start" style="direction: ltr; font: 600 {fs}px Fredoka, Rubik, sans-serif" fill="{ink}">{SLOGAN}</text></svg></div>')


ICONS = """<div style="display: flex; gap: {g}px; align-items: center">
<span class="ico" role="img" aria-label="Facebook"><svg width="{i}" height="{i}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#1877F2"/><path d="M13.3 20v-6.4h2.2l.35-2.6H13.3V9.4c0-.75.22-1.27 1.3-1.27h1.38V5.8a18 18 0 0 0-2-.1c-2 0-3.35 1.2-3.35 3.45V11H8.4v2.6h2.23V20z" fill="#fff"/></svg></span>
<span class="ico" role="img" aria-label="Instagram"><svg width="{i}" height="{i}" viewBox="0 0 24 24" fill="none" stroke="#E1306C" stroke-width="2.2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="#E1306C" stroke="none"/></svg></span>
<span class="ico" role="img" aria-label="YouTube"><svg width="{i}" height="{i}" viewBox="0 0 24 24" aria-hidden="true"><rect x="1.5" y="5" width="21" height="14" rx="4" fill="#FF0000"/><path d="M10 9 L15.5 12 L10 15 Z" fill="#fff"/></svg></span>
</div>"""


def page(title, W, H, body, lang="he"):
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&amp;family=Rubik:wght@400;500;700&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
.ico{{display:flex;align-items:center;justify-content:center;border-radius:50%;background:#fff;box-shadow:0 4px 0 rgba(0,0,0,.18)}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
"""


def cover(k, st):
    W, H, s = 1640, 856, 56
    spots = [(-.03, .06, 4, 2, -14), (.9, -.06, 2, 4, 18), (.93, .62, 4, 2, -22), (.02, .8, 3, 2, 12),
             (.17, .42, 2, 2, -8), (.79, .3, 2, 2, 10), (.33, -.05, 2, 1, 6)]
    lock_h = {"A": 250, "B": 400, "C": 470}[k]
    card = ""
    body = f"""<div style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
<div style="position: absolute; left: 0; right: 0; top: 0; bottom: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 26px">
<div style="{card}">{logo(k, st, lock_h)}</div>
</div>
</div>"""
    return page(f"AFOL-IL – קאבר לקבוצת פייסבוק ({k})", W, H, body), (W, H)


SOC = {
 "Instagram": '<svg width="{i}" height="{i}" viewBox="0 0 24 24" fill="none" stroke="#E1306C" stroke-width="2.2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="#E1306C" stroke="none"/></svg>',
 "TikTok": '<svg width="{i}" height="{i}" viewBox="0 0 24 24" aria-hidden="true"><path d="M16.6 5.8a4.3 4.3 0 0 1-1-2.8h-3.1v12.4a2.6 2.6 0 1 1-2.6-2.6c.3 0 .5 0 .8.1V9.7a5.8 5.8 0 1 0 5 5.7V9.2a7.3 7.3 0 0 0 4.3 1.4V7.5a4.3 4.3 0 0 1-3.4-1.7z" fill="#111111"/></svg>',
 "YouTube": '<svg width="{i}" height="{i}" viewBox="0 0 24 24" aria-hidden="true"><rect x="1.5" y="5" width="21" height="14" rx="4" fill="#FF0000"/><path d="M10 9 L15.5 12 L10 15 Z" fill="#fff"/></svg>',
 "Facebook": '<svg width="{i}" height="{i}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#1877F2"/><path d="M13.3 20v-6.4h2.2l.35-2.6H13.3V9.4c0-.75.22-1.27 1.3-1.27h1.38V5.8a18 18 0 0 0-2-.1c-2 0-3.35 1.2-3.35 3.45V11H8.4v2.6h2.23V20z" fill="#fff"/></svg>',
}


def socials(i=44, box=76, gap=22):
    cells = "".join(f'<span class="ico" role="img" aria-label="{n}" style="width: {box}px; height: {box}px">{svg.format(i=i)}</span>' for n, svg in SOC.items())
    return f'<div style="display: flex; gap: {gap}px; align-items: center">{cells}</div>'


def profile(k, st):
    W = H = 1080
    s = 54
    spots = [(-.04, .04, 4, 2, -14), (.86, -.04, 2, 4, 18), (.88, .76, 4, 2, -24), (.03, .86, 3, 2, 12)]
    lock_h = {"A": 200, "B": 360, "C": 430}[k]
    bg = {"A": "#FFFFFF", "B": "#FFC72C", "C": "#123F8C"}[k]
    body = f"""<div style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}">
{bricks(st, W, H, s, spots)}
<div style="position: absolute; left: 110px; top: 110px; width: 860px; height: 860px; display: flex; flex-direction: column; align-items: center; justify-content: center">
{logo(k, st, lock_h)}
<div style="margin-top: 40px">{socials(i=44, box=78, gap=20)}</div>
</div>
</div>"""
    return page(f"AFOL-IL – תמונת פרופיל ({k})", W, H, body, lang="en"), (W, H)


def post(k, st):
    W, H, s = 1080, 1350, 54
    spots = [(-.05, -.02, 4, 2, -12), (.86, .02, 2, 3, 16), (.9, .9, 3, 2, -18), (-.04, .92, 3, 2, 14)]
    lock_h = {"A": 150, "B": 240, "C": 170}[k]
    row = lambda label, val: (f'<div style="display: flex; gap: 18px; align-items: baseline; padding: 26px 0; border-top: 2px solid {"#EEEDE8" if k != "C" else "#24508F"}">'
                              f'<span style="flex: 0 0 200px; font: 600 36px/1.3 Fredoka, Rubik, sans-serif; color: {st["accent"] if k != "B" else "#C0221D"}">{label}</span>'
                              f'<span style="font: 500 40px/1.3 Rubik, sans-serif; color: {st["ink"]}">{val}</span></div>')
    body = f"""<div dir="rtl" style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
<div style="position: absolute; inset: 0; box-sizing: border-box; padding: 130px 90px 80px; display: flex; flex-direction: column; align-items: center; justify-content: space-between; gap: 40px">
{logo(k, st, lock_h)}
<div style="align-self: stretch; border-radius: 44px; padding: 64px 64px 44px; background: {st['card']}; box-shadow: 0 14px 0 rgba(0,0,0,.14)">
<h1 style="margin: 0 0 36px; font: 700 92px/1.05 Fredoka, Rubik, sans-serif; color: {st['ink']}">מפגש הקהילה הבא</h1>
{row('תאריך', '[יום ותאריך]')}
{row('שעה', '[שעה]')}
{row('מקום', '[כתובת]')}
{row('מביאים', '[MOC או סט לבנייה]')}
</div>
</div>
</div>"""
    return page(f"AFOL-IL – פוסט הודעה ({k})", W, H, body), (W, H)


def event(k, st):
    W, H, s = 1920, 1005, 60
    spots = [(-.03, .05, 4, 2, -14), (.9, -.06, 2, 4, 18), (.92, .7, 4, 2, -20), (.36, .86, 3, 2, 10), (.04, .78, 2, 2, -8)]
    lock_h = {"A": 220, "B": 380, "C": 240}[k]
    card_lock = ""
    body = f"""<div dir="rtl" style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
<div style="position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; gap: 90px; padding: 0 140px">
<div style="flex: 0 1 820px; border-radius: 48px; padding: 60px 64px; background: {st['card']}; box-shadow: 0 14px 0 rgba(0,0,0,.14)">
<div style="font: 600 34px/1.2 Fredoka, Rubik, sans-serif; color: {st['accent'] if k != 'B' else '#C0221D'}">אירוע קהילה</div>
<h1 style="margin: 12px 0 22px; font: 700 96px/1.02 Fredoka, Rubik, sans-serif; color: {st['ink']}">[שם האירוע]</h1>
<div style="font: 500 40px/1.35 Rubik, sans-serif; color: {st['soft'] if k != 'B' else '#3A3420'}">[תאריך] · [מקום]</div>
</div>
<div style="{card_lock}">{logo(k, st, lock_h)}</div>
</div>
</div>"""
    return page(f"AFOL-IL – קאבר לאירוע ({k})", W, H, body), (W, H)


def side_bricks(colors, s=56):
    out = []
    for i, (c, n) in enumerate(colors):
        face, hi, ring = BR[c]
        studs = "".join(f'<span style="position: absolute; top: -{s*0.26:.0f}px; left: {s*(j+0.22):.0f}px; width: {s*0.56:.0f}px; height: {s*0.3:.0f}px; border-radius: {s*0.08:.0f}px {s*0.08:.0f}px 0 0; background: {face}"></span>' for j in range(n))
        out.append(f'<span style="position: relative; display: block; width: {n*s}px; height: {s*1.1:.0f}px; border-radius: {s*0.12:.0f}px; background: {face}; box-shadow: inset 0 -{s*0.16:.0f}px 0 {ring}55">{studs}</span>')
    return '<div aria-hidden="true" dir="ltr" style="display: flex; gap: 10px; align-items: flex-end; margin-top: 44px">' + "".join(out) + "</div>"


def post_frame(k, st, title, inner):
    W, H, s = 1080, 1350, 54
    spots = [(-.05, -.02, 4, 2, -12), (.86, .02, 2, 3, 16), (.9, .9, 3, 2, -18), (-.04, .92, 3, 2, 14)]
    lock_h = {"A": 150, "B": 240, "C": 170}[k]
    body = f"""<div dir="rtl" style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
<div style="position: absolute; inset: 0; box-sizing: border-box; padding: 130px 90px 80px; display: flex; flex-direction: column; align-items: center; justify-content: space-between; gap: 40px">
{logo(k, st, lock_h)}
<div style="align-self: stretch; border-radius: 44px; padding: 64px 64px 56px; background: {st['card']}; box-shadow: 0 14px 0 rgba(0,0,0,.14)">
{inner}
</div>
</div>
</div>"""
    return page(title, W, H, body), (W, H)


def lbl(k, st, text):
    acc = st["accent"] if k != "B" else "#C0221D"
    return f'<div style="font: 600 36px/1.2 Fredoka, Rubik, sans-serif; color: {acc}">{text}</div>'


def side_brick(c, n, s, extra=""):
    face, hi, ring = BR[c]
    studs = "".join(f'<span style="position: absolute; top: -{s*0.26:.0f}px; left: {s*(j+0.22):.0f}px; width: {s*0.56:.0f}px; height: {s*0.3:.0f}px; border-radius: {s*0.08:.0f}px {s*0.08:.0f}px 0 0; background: {face}"></span>' for j in range(n))
    return f'<span aria-hidden="true" style="position: absolute; display: block; width: {n*s}px; height: {s*1.1:.0f}px; border-radius: {s*0.12:.0f}px; background: {face}; box-shadow: inset 0 -{s*0.16:.0f}px 0 {ring}66, 0 8px 0 rgba(0,0,0,.16); {extra}">{studs}</span>'


def builder(legs="#2C64D6", body="#D9261C", w=300):
    """Classic minifigure, front view, drawn to the real proportions: stud on the head, cylinder head,
    trapezoid torso, arms down the sides with open C hands, hip piece and two legs."""
    y_ = "#FFD43B"
    return f"""<svg width="{w}" height="{round(w * 1.5)}" viewBox="150 392 620 950" aria-hidden="true">
<path d="M332 670 Q288 664 266 706 L190 928 L266 952 L320 800 Z" fill="{body}"/><path d="M588 670 Q632 664 654 706 L730 928 L654 952 L600 800 Z" fill="{body}"/>
<path d="M300 690 L232 900" stroke="#FFFFFF" stroke-opacity=".25" stroke-width="10" stroke-linecap="round"/><path d="M620 690 L688 900" stroke="#000" stroke-opacity=".12" stroke-width="10" stroke-linecap="round"/>
<rect x="210" y="930" width="44" height="34" rx="8" fill="{y_}" transform="rotate(18 232 947)"/><rect x="666" y="930" width="44" height="34" rx="8" fill="{y_}" transform="rotate(-18 688 947)"/>
<path d="M196 1012 A36 36 0 1 1 252 1016" fill="none" stroke="{y_}" stroke-width="24" stroke-linecap="round"/>
<path d="M724 1012 A36 36 0 1 0 668 1016" fill="none" stroke="{y_}" stroke-width="24" stroke-linecap="round"/>
<rect x="290" y="1012" width="164" height="328" rx="6" fill="{legs}"/><rect x="466" y="1012" width="164" height="328" rx="6" fill="{legs}"/>
<rect x="436" y="1012" width="48" height="140" fill="{legs}"/>
<rect x="290" y="1012" width="340" height="10" fill="#000" opacity=".14"/>
<rect x="290" y="1148" width="164" height="8" fill="#000" opacity=".1"/><rect x="466" y="1148" width="164" height="8" fill="#000" opacity=".1"/>
<rect x="290" y="1262" width="164" height="10" fill="#000" opacity=".16"/><rect x="466" y="1262" width="164" height="10" fill="#000" opacity=".16"/>
<rect x="288" y="958" width="344" height="58" rx="6" fill="{legs}"/><rect x="288" y="1000" width="344" height="16" fill="#000" opacity=".12"/>
<path d="M340 664 L580 664 Q590 664 592 674 L636 962 L284 962 L328 674 Q330 664 340 664 Z" fill="{body}"/>
<path d="M340 664 L380 664 L340 962 L284 962 L328 674 Q330 664 340 664 Z" fill="#FFFFFF" opacity=".1"/>
<rect x="388" y="634" width="144" height="36" rx="4" fill="#E9B500"/>
<rect x="406" y="398" width="110" height="46" rx="10" fill="{y_}"/><rect x="406" y="430" width="110" height="10" fill="#000" opacity=".08"/>
<rect x="344" y="432" width="234" height="214" rx="46" fill="{y_}"/>
<rect x="360" y="446" width="40" height="186" rx="20" fill="#FFFFFF" opacity=".22"/><rect x="344" y="604" width="234" height="42" rx="21" fill="#000" opacity=".06"/>
<circle cx="433" cy="530" r="15" fill="#1D1D1B"/><circle cx="497" cy="530" r="15" fill="#1D1D1B"/>
<path d="M428 566 Q464 596 502 568" fill="none" stroke="#1D1D1B" stroke-width="10" stroke-linecap="round"/>
</svg>"""


def deco(items):
    """Playful bits: 1x1 round pieces, sparkle stars and instruction-style step numbers."""
    out = []
    for kind, x, y, c, size in items:
        if kind == "dot":
            face, hi, ring = BR[c]
            out.append(f'<span aria-hidden="true" style="position: absolute; left: {x}px; top: {y}px; width: {size}px; height: {size}px; border-radius: 50%; '
                       f'background: radial-gradient(circle, {hi} 0 {size * .3:.0f}px, {ring} {size * .3:.0f}px {size * .3 + 3:.0f}px, {face} {size * .3 + 4:.0f}px); box-shadow: 0 {size * .12:.0f}px 0 rgba(0,0,0,.18)"></span>')
        elif kind == "star":
            out.append(f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 40 40" style="position: absolute; left: {x}px; top: {y}px">'
                       f'<path d="M20 0 L24 16 L40 20 L24 24 L20 40 L16 24 L0 20 L16 16 Z" fill="{c}"/></svg>')
        elif kind == "step":
            out.append(f'<span aria-hidden="true" style="position: absolute; left: {x}px; top: {y}px; width: {size}px; height: {size}px; border-radius: 50%; background: #FFFFFF; '
                       f'border: 5px solid #1D1D1B; box-sizing: border-box; display: flex; align-items: center; justify-content: center; font: 700 {size * .55:.0f}px/1 Fredoka, sans-serif; color: #1D1D1B; box-shadow: 0 6px 0 rgba(0,0,0,.18)">{c}</span>')
    return "\n".join(out)


def post_weekend(k, st):
    W, H, s = 1080, 1350, 54
    spots = [(-.05, -.02, 4, 2, -12), (.88, .03, 2, 3, 16)]
    lock_h = {"A": 120, "B": 190, "C": 136}[k]
    legs = {"A": "#1E63C6", "B": "#1E63C6", "C": "#2B2D33"}[k]
    tag_bg, tag_ink = {"A": ("#FFC72C", "#1D1D1B"), "B": ("#1D1D1B", "#FFFFFF"), "C": ("#FFC72C", "#1D1D1B")}[k]
    pile = "".join([
        side_brick("R", 3, 70, "left: 70px; top: 1150px; transform: rotate(-4deg)"),
        side_brick("B", 2, 70, "left: 140px; top: 1072px; transform: rotate(6deg)"),
        side_brick("Y", 2, 70, "left: 300px; top: 1160px; transform: rotate(10deg)"),
        side_brick("G", 1, 70, "left: 250px; top: 1060px; transform: rotate(-16deg)"),
        side_brick("W" if k != "A" else "B", 1, 70, "left: 420px; top: 1210px; transform: rotate(22deg)"),
    ])
    body = f"""<div dir="rtl" style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
<div style="position: absolute; top: 70px; left: 0; right: 0; display: flex; justify-content: center">{logo(k, st, lock_h)}</div>
<div style="position: absolute; left: 70px; right: 70px; top: {150 + lock_h + round(logo_dims(st["lock"], lock_h)[1] * 1.25) + logo_dims(st["lock"], lock_h)[2]}px; transform: rotate(-2.5deg); background: #FFFFFF; border-radius: 60px; padding: 56px 70px 64px; box-shadow: 0 16px 0 rgba(0,0,0,.16)">
<div style="font: 600 40px/1.2 Fredoka, Rubik, sans-serif; color: #E3342F">שאלת סוף השבוע</div>
<div style="margin-top: 8px; font: 700 150px/1 Fredoka, Rubik, sans-serif; color: #1D1D1B">מה בונים</div>
<div style="font: 700 150px/1.05 Fredoka, Rubik, sans-serif; color: #E3342F">הסופ״ש?</div>
<span aria-hidden="true" style="position: absolute; bottom: -38px; right: 210px; width: 80px; height: 80px; background: #FFFFFF; transform: rotate(45deg) skew(8deg, 8deg); border-radius: 10px"></span>
</div>
<div style="position: absolute; left: 70px; top: 905px; transform: rotate(4deg); background: {tag_bg}; color: {tag_ink}; border-radius: 22px; padding: 22px 34px; font: 600 44px/1.25 Fredoka, Rubik, sans-serif; box-shadow: 0 10px 0 rgba(0,0,0,.16)">שתפו תמונה בתגובות!<br><span style="font-weight: 500; font-size: 34px">סט חדש, MOC או ערימת חלקים</span></div>
{pile}
{deco([("star", 960, 700, "#FFFFFF" if k != "A" else "#FFC72C", 54), ("star", 600, 760, "#FFFFFF" if k != "A" else "#E3342F", 34), ("dot", 500, 1040, "G", 58), ("dot", 560, 1110, "R", 46), ("dot", 990, 1080, "Y" if k != "B" else "W", 50), ("star", 80, 820, "#FFFFFF" if k != "A" else "#1E63C6", 40)])}
<div style="position: absolute; right: 120px; top: 770px">{builder()}</div>
{side_brick("Y" if k != "B" else "B", 4, 90, "right: 105px; top: 1218px")}
</div>"""
    return page(f"AFOL-IL – פוסט מה בונים הסופ״ש ({k})", W, H, body), (W, H)


def post_tip(k, st):
    soft = st["soft"] if k != "B" else "#3A3420"
    if k == "A":
        soft = "#55534E"
    line = "#EEEDE8" if k != "C" else "#24508F"
    inner = f"""{lbl(k, st, 'טיפ בנייה')}
<h1 dir="ltr" style="margin: 10px 0 0; text-align: right; font: 700 150px/1 Fredoka, sans-serif; color: {st['ink']}">SNOT</h1>
<div dir="ltr" style="text-align: right; font: 600 40px/1.3 Fredoka, sans-serif; color: {soft}">Studs Not On Top</div>
<p style="margin: 30px 0 0; padding-top: 30px; border-top: 2px solid {line}; font: 400 42px/1.4 Rubik, sans-serif; color: {st['ink']}">בנייה שבה הזיזים פונים הצידה ולא למעלה. ככה מקבלים משטחים חלקים, זוויות ופרטים שאי אפשר להשיג בבנייה רגילה.</p>
<p style="margin: 24px 0 0; font: 500 38px/1.4 Rubik, sans-serif; color: {soft}">החלקים שעושים את זה: ברקטים ולבנים עם זיזים בצד.</p>"""
    return post_frame(k, st, f"AFOL-IL – פוסט טיפ בנייה ({k})", inner)


INK_ON = {"R": "#FFFFFF", "B": "#FFFFFF", "G": "#FFFFFF", "Y": "#1D1D1B", "W": "#1D1D1B"}


def brick_box(c, w, h, inner, pos, stud=64):
    """A side-view brick with studs on top that carries text."""
    face, hi, ring = BR[c]
    n = max(2, round(w / (stud * 1.9)))
    studs = "".join(f'<span style="position: absolute; top: -{stud * 0.36:.0f}px; left: {w * (j + 0.5) / n - stud / 2:.0f}px; width: {stud}px; height: {stud * 0.4:.0f}px; border-radius: 8px 8px 0 0; background: {face}"></span>' for j in range(n))
    return (f'<div style="position: absolute; {pos}; width: {w}px; height: {h}px; box-sizing: border-box; border-radius: 16px; background: {face}; '
            f'box-shadow: inset 0 -18px 0 {ring}66, 0 10px 0 rgba(0,0,0,.18); color: {INK_ON[c]}; display: flex; flex-direction: column; justify-content: center; padding: 0 40px 12px">{studs}{inner}</div>')


def two_line(label, value, big=48):
    return (f'<div style="font: 600 30px/1.2 Fredoka, Rubik, sans-serif; opacity: .85">{label}</div>'
            f'<div style="font: 700 {big}px/1.15 Fredoka, Rubik, sans-serif">{value}</div>')


TOWER = {"A": "RYBG", "B": "RBGW", "C": "RYWG"}
LEGS = {"A": "#1E63C6", "B": "#1E63C6", "C": "#2B2D33"}


def head_logo(k, st, top=64):
    lock_h = {"A": 120, "B": 190, "C": 136}[k]
    lw, fs, mt = logo_dims(st["lock"], lock_h)
    return (f'<div style="position: absolute; top: {top}px; left: 0; right: 0; display: flex; justify-content: center">{logo(k, st, lock_h)}</div>',
            top + lock_h + round(fs * 1.25) + mt)


def sticker(text, top, rot, size=96, sub=""):
    subh = f'<div style="font: 600 38px/1.2 Fredoka, Rubik, sans-serif; color: #E3342F; margin-bottom: 4px">{sub}</div>' if sub else ""
    return (f'<div style="position: absolute; left: 70px; right: 70px; top: {top}px; transform: rotate({rot}deg); background: #FFFFFF; border-radius: 48px; '
            f'padding: 40px 60px 48px; box-shadow: 0 14px 0 rgba(0,0,0,.16)">{subh}<div style="font: 700 {size}px/1.02 Fredoka, Rubik, sans-serif; color: #1D1D1B">{text}</div></div>')


def post(k, st):
    W, H, s = 1080, 1350, 54
    spots = [(-.05, -.02, 4, 2, -12), (.88, .03, 2, 3, 16)]
    hl, y = head_logo(k, st)
    c = TOWER[k]
    rows = [("תאריך", "[יום ותאריך]"), ("שעה", "[שעה]"), ("מקום", "[כתובת]"), ("מביאים", "[MOC או סט לבנייה]")]
    tower, top = [], y + 340
    for i, (lab, val) in enumerate(rows):
        w = [600, 640, 580, 660][i]
        right = [70, 50, 90, 60][i]
        tower.append(brick_box(c[i], w, 138, two_line(lab, val, 46), f"right: {right}px; top: {top + i * 166}px"))
        tower.append(deco([("step", W - right - w - 40, top + i * 166 + 34, str(i + 1), 76)]))
    body = f"""<div dir="rtl" style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
{hl}
{sticker('מפגש הקהילה הבא', y + 50, -2, 104, 'נפגשים ובונים!')}
{''.join(tower)}
{deco([("star", 300, top - 60, "#FFFFFF" if k != "A" else "#FFC72C", 50), ("star", 230, top + 80, "#FFFFFF" if k != "A" else "#E3342F", 30), ("dot", 330, H - 120, "R", 54), ("dot", 400, H - 90, "B" if k != "C" else "W", 44)])}
<div style="position: absolute; left: 56px; top: {H - 140 - 450}px">{builder()}</div>
{side_brick("Y" if k != "B" else "B", 3, 100, f"left: 50px; top: {H - 150}px")}
</div>"""
    return page(f"AFOL-IL – פוסט הודעה ({k})", W, H, body), (W, H)


def turn_arrow(color):
    return (f'<svg width="190" height="150" viewBox="0 0 190 150" aria-hidden="true"><path d="M20 120 Q30 20 150 40" fill="none" stroke="{color}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M128 10 L172 44 L124 68 Z" fill="{color}"/></svg>')


def post_tip(k, st):
    W, H, s = 1080, 1350, 54
    spots = [(-.05, -.02, 4, 2, -12), (.88, .03, 2, 3, 16)]
    hl, y = head_logo(k, st)
    card = f"""<div style="position: absolute; left: 70px; right: 70px; top: {y + 50}px; transform: rotate(2deg); background: #FFFFFF; border-radius: 48px; padding: 44px 60px 50px; box-shadow: 0 14px 0 rgba(0,0,0,.16)">
<div style="font: 600 38px/1.2 Fredoka, Rubik, sans-serif; color: #E3342F">טיפ בנייה</div>
<div dir="ltr" style="text-align: right; font: 700 150px/1 Fredoka, sans-serif; color: #1D1D1B">SNOT</div>
<div dir="ltr" style="text-align: right; font: 600 40px/1.3 Fredoka, sans-serif; color: #55534E">Studs Not On Top</div>
<p style="margin: 22px 0 0; font: 500 40px/1.4 Rubik, sans-serif; color: #1D1D1B">מסובבים לבנים על הצד, ומקבלים משטחים חלקים וזוויות שאי אפשר לבנות רגיל.</p>
</div>"""
    ink = "#FFFFFF" if k == "C" else "#1D1D1B"
    demo_top = H - 400
    demo = (side_brick("Y" if k != "B" else "B", 4, 90, f"right: 90px; top: {demo_top + 230}px")
            + side_brick("R", 2, 90, f"right: 270px; top: {demo_top + 130}px")
            + side_brick("B" if k != "C" else "W", 2, 90, f"right: 110px; top: {demo_top + 70}px; transform: rotate(90deg)")
            + f'<div style="position: absolute; right: 300px; top: {demo_top - 110}px">{turn_arrow(ink)}</div>'
            + f'<div style="position: absolute; right: 70px; top: {demo_top - 120}px; transform: rotate(6deg); background: #FFC72C; color: #1D1D1B; border-radius: 18px; padding: 12px 24px; font: 700 36px/1.2 Fredoka, Rubik, sans-serif; box-shadow: 0 8px 0 rgba(0,0,0,.16)">פשוט מסובבים!</div>')
    body = f"""<div dir="rtl" style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
{hl}
{card}
{demo}
{deco([("star", 420, demo_top - 40, "#FFFFFF" if k != "A" else "#FFC72C", 46), ("dot", 360, H - 110, "Y" if k != "B" else "W", 52), ("star", 990, demo_top + 20, "#FFFFFF" if k != "A" else "#1E63C6", 32)])}
<div style="position: absolute; left: 70px; top: {H - 140 - 450}px">{builder()}</div>
{side_brick("G", 3, 100, f"left: 60px; top: {H - 150}px")}
</div>"""
    return page(f"AFOL-IL – פוסט טיפ בנייה ({k})", W, H, body), (W, H)


def event(k, st):
    W, H, s = 1920, 1005, 60
    spots = [(-.03, .05, 4, 2, -14), (.42, -.06, 2, 4, 18), (.04, .8, 2, 2, -8), (.46, .86, 3, 2, 10)]
    c = TOWER[k]
    lock_h = {"A": 200, "B": 330, "C": 220}[k]
    x0 = 860
    tower = (brick_box(c[0], 900, 210, two_line("אירוע קהילה", "[שם האירוע]", 92), f"left: {x0}px; top: 320px", 80)
             + brick_box(c[1], 700, 128, two_line("מתי", "[תאריך] · [שעה]", 50), f"left: {x0 + 140}px; top: 560px")
             + brick_box(c[2], 780, 128, two_line("איפה", "[מקום]", 50), f"left: {x0 + 60}px; top: 718px")
             + side_brick(c[3], 9, 104, f"left: {x0 - 20}px; top: 876px"))
    body = f"""<div dir="rtl" style="position: relative; width: {W}px; height: {H}px; overflow: hidden; {plate(st, s)}; font-family: Fredoka, Rubik, sans-serif">
{bricks(st, W, H, s, spots)}
<div style="position: absolute; left: 60px; width: 720px; top: 0; bottom: 0; display: flex; align-items: center; justify-content: center">{logo(k, st, lock_h)}</div>
{tower}
{deco([("step", x0 - 60, 560 + 26, "1", 76), ("step", x0 - 60, 718 + 26, "2", 76), ("star", x0 + 820, 230, "#FFFFFF" if k != "A" else "#FFC72C", 56), ("star", 700, 160, "#FFFFFF" if k != "A" else "#E3342F", 36), ("dot", 120, 860, "Y" if k != "B" else "R", 56), ("dot", 640, 880, "G", 48)])}
<div style="position: absolute; left: {x0 + 60}px; top: {320 - 300}px">{builder(w=200)}</div>
<div style="position: absolute; left: {x0 + 320}px; top: 110px; transform: rotate(-4deg); background: #FFFFFF; color: #1D1D1B; border-radius: 30px; padding: 20px 34px; font: 700 50px/1.1 Fredoka, Rubik, sans-serif; box-shadow: 0 10px 0 rgba(0,0,0,.16)">בואו לבנות איתנו!</div>
</div>"""
    return page(f"AFOL-IL – קאבר לאירוע ({k})", W, H, body), (W, H)


boards = {}
for k, st in STYLE.items():
    for kind, fn, label in (("Cover", cover, "קאבר לקבוצה 1640×856"), ("Profile", profile, "תמונת פרופיל 1080×1080"),
                            ("Post", post, "פוסט הודעה 1080×1350"), ("Event", event, "קאבר לאירוע 1920×1005"),
                            ("Weekend", post_weekend, "פוסט מה בונים הסופ״ש 1080×1350"), ("Tip", post_tip, "פוסט טיפ בנייה 1080×1350")):
        html, (w, h) = fn(k, st)
        name = f"{k}-{kind}.dc.html"
        open(os.path.join(P, name), "w").write(html)
        boards[name] = dict(w=w, h=h, title=f"{k} · {st['name']} – {label}")
json.dump(boards, open(os.path.join(P, "..", "kit-boards.json"), "w"), ensure_ascii=False)
print(len(boards), "boards")
