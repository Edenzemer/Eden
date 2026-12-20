"""Write the AFOL-IL client deck files (deck.json, deck.css, slides)."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project")
os.makedirs(os.path.join(R, "slides"), exist_ok=True)
B = lambda i: "/_blob/" + i
IMG = {
    "A": dict(cover="bfda680c5090b72f0bd599e6e30f01a8", event="751c4b75d103d0c1a7a6f6a043a7470e", post="3a75bf15254eff0153c6472a96297309",
              profile="54a9b59acb5d0f4fededc79a57984522", tip="4fe75380796001047809027a5393d64e", weekend="0288e1ec37b40f713bd8a30b1dbe3517",
              logo=("9cd620ad3b2c3752abe92b0ea170e026", 1245 / 473)),
    "B": dict(cover="bc88a3a83c17d7e4a0642509cf7bede8", event="0a02a853b230d057e7be968142b93bf2", post="0d2b16f39bf4fc3f7b0313086236861d",
              profile="746ead03f5b28449c47c3ea4392447ea", tip="32610d8a35fcc4e86e011c75f6546fa8", weekend="1312e8d5977ae2b7cb647b5e11558202",
              logo=("995bcee6103cda13f9ba0617321f6eeb", 1063 / 663)),
    "C": dict(cover="86f403f7805ddf63e1039e5038d8431f", event="fc8e8d6624c9c31948d3d63c8799b655", post="bb897d4df3e3ca7c227e2c274b0c8c07",
              profile="e762dac43790a4722f9ff5fbcdc893c2", tip="fdace3cee118d65b620350af43b8c190", weekend="4abaa96e1aeeac56190143503a6bd7bf",
              logo=("cc4f0c1ca9c0bede0a0db9b171a78624", 1221 / 469)),
}
LOCK = {"A": ("a8efa7a7a25c68e3239839b74c353746", 784 / 256), "B": ("61ba85b36bf906054fa0de1f81a6a40c", 381.6 / 256),
        "C": ("f5a9dac2418be056630f2b463ea40441", 698.8 / 256), "A-dark": ("308ae9acfdc006c178369162183ba7e6", 784 / 256)}

DIR = {
    "A": dict(name="אותיות מלבנים", idea="כל אות בנויה מלבנים ובצבע משלה, כך שהשם עצמו הוא יצירת לגו.",
              fit="הכי צבעוני ומשחקי מבין השלושה. נראה הכי טוב על רקע לבן או בהיר.",
              sw=[("#E3342F", "אדום"), ("#FFB400", "צהוב"), ("#1E63C6", "כחול"), ("#2BA84A", "ירוק"), ("#0038B8", "כחול IL")],
              lock_alt="לוגו AFOL-IL שבו כל אות בנויה מלבנים בצבע אחר"),
    "B": dict(name="לבנה אחת", idea="לבנה אדומה אחת, והשם AFOL-IL חצוב בתוכה באותיות של לבנים.",
              fit="הכי פשוט ומזוהה. עובד על כל רקע, ובולט מרחוק בפיד.",
              sw=[("#E3342F", "אדום"), ("#FFC72C", "צהוב"), ("#1D1D1B", "שחור")],
              lock_alt="לוגו AFOL-IL: לבנה אדומה עם השם חצוב בלבן"),
    "C": dict(name="ה־A המוערמת", idea="ארבע שורות של לבנים נערמות לצורת A, ולידן השם באותיות של לבנים.",
              fit="הכי מקורי. לסמל יש חיים משלו, והוא עובד גם לבד כאייקון.",
              sw=[("#123F8C", "כחול לילה"), ("#FFC72C", "צהוב"), ("#E3342F", "אדום"), ("#1E63C6", "כחול"), ("#2BA84A", "ירוק")],
              lock_alt="לוגו AFOL-IL: A בנויה מארבע שורות לבנים צבעוניות, ולידה השם"),
}


def lock(key, h, alt):
    i, r = LOCK[key]
    return f'<img src="{B(i)}" alt="{alt}" style="width:{h * r:.0f}px;height:{h}px;object-fit:contain">'


def sec(sid, cls, body, notes=""):
    aside = f"\n<aside>{notes}</aside>" if notes else ""
    return f'<section id="{sid}" class="{cls}" lang="he" dir="rtl">\n{body}{aside}\n</section>\n'


slides = []
NAME = {"A": "אותיות מלבנים", "B": "לבנה אחת", "C": "ה־A המוערמת"}


def one(sid, k, title, stage, cls="light"):
    slides.append((sid, sec(sid, cls, f'<div class="head"><p class="eyebrow">{k} · {NAME[k]}</p><h2>{title}</h2></div>\n<div class="stage">{stage}</div>')))


slides.append(("cover", sec("cover", "dark cover", """<p class="eyebrow gold">AFOL-IL · Adult Fans of LEGO Israel</p>
<h1>מעטפת גרפית<br>ל־AFOL-IL</h1>
<p class="lede">שלושה כיווני עיצוב. לכל כיוון: לוגו, תמונת פרופיל, קאבר לפייסבוק, פוסטים קבועים וקאבר לאירוע.</p>
<div class="bar" aria-hidden="true"><i style="background:#E3342F"></i><i style="background:#FFC72C"></i><i style="background:#1E63C6"></i><i style="background:#2BA84A"></i></div>""")))

LOGO_W = {"A": 1400, "B": 960, "C": 1400}
for k in "ABC":
    im, l = IMG[k], k.lower()
    i, r = im["logo"]
    w = LOGO_W[k]
    one(f"{l}-logo", k, "הלוגו", f'<div class="tile"><img src="{B(i)}" alt="{DIR[k]["lock_alt"]}, ומתחתיו הסלוגן The Israeli Adult Fans of LEGO" style="width:{w}px;height:{w / r:.0f}px"></div>')
    one(f"{l}-profile", k, "תמונת פרופיל", f'<img class="round" src="{B(im["profile"])}" alt="תמונת פרופיל, כיוון {k}: הלוגו, הסלוגן ואייקונים של אינסטגרם, טיקטוק, יוטיוב ופייסבוק">')
    one(f"{l}-cover", k, "קאבר לקבוצת הפייסבוק", f'<img class="wide" src="{B(im["cover"])}" alt="קאבר לקבוצת הפייסבוק, כיוון {k}">')
    posts = "".join(f'<figure><img class="tall" src="{B(im[key])}" alt="פוסט {t}, כיוון {k}"><figcaption>{t}</figcaption></figure>'
                    for key, t in [("weekend", "מה בונים הסופ״ש?"), ("tip", "טיפ בנייה"), ("post", "מפגש הקהילה הבא")])
    one(f"{l}-posts", k, "פוסטים קבועים", f'<div class="posts">{posts}</div>')
    one(f"{l}-event", k, "קאבר לאירוע", f'<img class="wide" src="{B(im["event"])}" alt="קאבר לאירוע, כיוון {k}">')

for sid, html in slides:
    open(os.path.join(R, "slides", sid + ".html"), "w").write(html)

deck = {"v": 5, "createdOnFiles": {"v": 1, "at": "2026-12-20T09:39:52Z"}, "lists": "css",
        "format": {"v": 1, "shared": ["project/deck.css"]}, "title": "AFOL-IL – זהות ויזואלית",
        "order": [s for s, _ in slides], "cover": "cover",
        "faces": {"rubik": {"family": "Rubik", "href": "https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700&display=swap"}},
        "designSystems": []}
json.dump(deck, open(os.path.join(R, "deck.json"), "w"), ensure_ascii=False, indent=1)

css = """section { padding:64px 96px; box-sizing:border-box; font-family:'Rubik', Arial, sans-serif; color:#17181C; background:#F4F2EC; display:flex; flex-direction:column; }
section.light { background:#F4F2EC; }
section.dark { background:#17181C; color:#F4F2EC; }
h1 { font-size:150px; line-height:1.02; font-weight:700; margin:0; }
h2 { font-size:56px; line-height:1.1; font-weight:700; margin:0; }
.eyebrow { font-size:28px; font-weight:600; color:#B81F1A; margin:0 0 8px; }
.gold { color:#FFC72C; }
.cover { padding:128px; justify-content:center; }
.lede { font-size:38px; line-height:1.45; color:#C9C5BB; margin:48px 0 0; width:1200px; }
.bar { display:flex; gap:16px; margin-top:64px; }
.bar i { display:block; width:120px; height:24px; border-radius:12px; }
.head { margin-bottom:28px; }
.stage { flex:1; display:flex; align-items:center; justify-content:center; min-height:0; }
.tile { width:100%; height:100%; background:#FFFFFF; border-radius:28px; display:flex; align-items:center; justify-content:center; }
.round { height:800px; width:800px; border-radius:24px; object-fit:cover; }
.wide { height:800px; aspect-ratio:1640/856; object-fit:cover; border-radius:12px; }
.posts { display:flex; gap:56px; }
.posts figure { margin:0; }
.tall { height:700px; aspect-ratio:1080/1350; object-fit:cover; border-radius:12px; display:block; }
figcaption { font-size:30px; font-weight:600; margin-top:16px; }
"""
open(os.path.join(R, "deck.css"), "w").write(css)
print(len(slides), "slides")
