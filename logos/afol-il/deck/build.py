"""Write the AFOL-IL client deck files (deck.json, deck.css, slides)."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project")
os.makedirs(os.path.join(R, "slides"), exist_ok=True)
B = lambda i: "/_blob/" + i
IMG = {
    "A": dict(cover="25cd31fa65b510611d780a27dfe3ff67", event="4edc667f5edc170ccd1f9ac424987b3d", post="8cd4751c5bab76c4449958d50fa0eb30",
              profile="1eb95ca925034503734a823b52cb17e4", tip="f87791272e1ee1951453a8aec3710b7f", weekend="8aa48319574415b9f910999a0c3518ca",
              logo=("9cd620ad3b2c3752abe92b0ea170e026", 1245 / 473)),
    "B": dict(cover="bc88a3a83c17d7e4a0642509cf7bede8", event="99346fd6a171c076fe20363fd58d356b", post="49cffdb63c51c8186d55076faa01942f",
              profile="d8eca051a0fdb52588a8c7f16fd78b75", tip="c5f9da5497c04fcafe5f2b3e139e1053", weekend="c1221432f4b8d9be0a6b3dadb35998b3",
              logo=("995bcee6103cda13f9ba0617321f6eeb", 1063 / 663)),
    "C": dict(cover="86f403f7805ddf63e1039e5038d8431f", event="f903671eab8f4aa8906922241fdb9938", post="8b06564fbee88a6d117f232b187b9780",
              profile="e74aa86c8b2a968e48dc2536721ec28b", tip="e3f4d7c6d195b081e8512e8987017eba", weekend="692a4b9e2090522adce0564f4088e691",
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


NUM = {"A": 1, "B": 2, "C": 3}


def one(sid, k, title, stage, cls="light"):
    slides.append((sid, sec(sid, cls, f'<div class="head"><p class="eyebrow">לוגו {NUM[k]} · {NAME[k]}</p><h2>{title}</h2></div>\n<div class="stage">{stage}</div>')))


slides.append(("cover", sec("cover", "dark cover", """<p class="eyebrow gold">AFOL-IL · Adult Fans of LEGO Israel</p>
<h1>מעטפת גרפית<br>ל־AFOL-IL</h1>
<p class="lede">שלושה כיווני עיצוב. לכל כיוון: לוגו, תמונת פרופיל, קאבר לפייסבוק, פוסטים קבועים וקאבר לאירוע.</p>
<div class="bar" aria-hidden="true"><i style="background:#E3342F"></i><i style="background:#FFC72C"></i><i style="background:#1E63C6"></i><i style="background:#2BA84A"></i></div>""")))

LOGO_W = {"A": 960, "B": 640, "C": 960}
for k in "ABC":
    im, l = IMG[k], k.lower()
    i, r = im["logo"]
    w = LOGO_W[k]
    one(f"{l}-logo", k, f"לוגו מספר {NUM[k]}", f'<div class="tile"><img src="{B(i)}" alt="{DIR[k]["lock_alt"]}, ומתחתיו הסלוגן The Israeli Adult Fans of LEGO" style="width:{w}px;height:{w / r:.0f}px"></div>')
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
.tile { width:100%; height:100%; display:flex; align-items:center; justify-content:center; }
.round { height:800px; width:800px; border-radius:24px; object-fit:cover; }
.wide { height:800px; aspect-ratio:1640/856; object-fit:cover; border-radius:12px; }
.posts { display:flex; gap:56px; }
.posts figure { margin:0; }
.tall { height:700px; aspect-ratio:1080/1350; object-fit:cover; border-radius:12px; display:block; }
figcaption { font-size:30px; font-weight:600; margin-top:16px; }
"""
open(os.path.join(R, "deck.css"), "w").write(css)
print(len(slides), "slides")
