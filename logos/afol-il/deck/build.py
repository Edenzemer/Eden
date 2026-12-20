"""Write the AFOL-IL client deck files (deck.json, deck.css, slides)."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project")
os.makedirs(os.path.join(R, "slides"), exist_ok=True)
B = lambda i: "/_blob/" + i
IMG = {
    "A": dict(cover="d0ce40c926f5afc87e2d9a8a9fc05f7d", profile="a14abaf00ab55b94bd0f8de87803e7ad", weekend="ed853943364ec57fb70b6e5454dcce45",
              tip="7e4e5abd449a89c7b86001f26077d0d9", post="19bc5deeb4c80c228dbe1a7e11d8c548", event="8df9d1717da7fcb74739db45b4ecfcb4"),
    "B": dict(cover="93e47cc80a8b17bf7fd8a301d3a1819b", profile="161c3c9265b532e929e53220892cc719", weekend="2b324673d7134749a6d9664a1803ab26",
              tip="07b92d471852ac5b7e1c12eba34debc0", post="62d3ccfbecf1c66b3f9016340bf12428", event="b7fefa988e5cb6dcfae07b41cc914a24"),
    "C": dict(cover="dd456d3656e0fffaab8b23fddbee3369", profile="932fabe0d632277e191983c7c80a8034", weekend="f4b9ec96e8a675b95bca104a58d703ea",
              tip="093475a451993421c267b28f6d9bb608", post="d2d125de7dd34af343bbd10ba4d35031", event="c3134873b33193dc0585346429e16e96"),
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
LH = {"A": 120, "B": 190, "C": 130}

def cols(cell):
    return '<div class="row">' + "".join(f'<div class="col"><div class="cell">{cell(k)}</div><p class="lab"><b>{k}</b> · {NAME[k]}</p></div>' for k in "ABC") + "</div>"

def page(sid, title, sub, cell, cls="light"):
    slides.append((sid, sec(sid, cls, f'<div class="head"><h2>{title}</h2><p class="sub">{sub}</p></div>\n' + cols(cell))))

page("cover", "AFOL-IL · זהות ויזואלית", "שלושה כיווני לוגו לקהילת מעריצי הלגו הבוגרים של ישראל",
     lambda k: f'<div class="tile">{lock(k, LH[k], DIR[k]["lock_alt"])}</div>')
page("profile", "תמונת פרופיל", "1080×1080 · השם המלא, הסלוגן ואייקונים של הרשתות, הכול בתוך העיגול",
     lambda k: f'<img class="round" src="{B(IMG[k]["profile"])}" alt="תמונת פרופיל, כיוון {k}">')
page("fbcover", "קאבר לקבוצת הפייסבוק", "1640×856 · הלוגו באמצע, כי בטלפון פייסבוק חותך את הצדדים",
     lambda k: f'<img class="wide" src="{B(IMG[k]["cover"])}" alt="קאבר לקבוצה, כיוון {k}">')
page("weekend", "פוסט קבוע: מה בונים הסופ״ש?", "1080×1350 · שאלה לקהילה בכל סוף שבוע",
     lambda k: f'<img class="tall" src="{B(IMG[k]["weekend"])}" alt="פוסט מה בונים הסופ״ש, כיוון {k}">')
page("tip", "פוסט קבוע: טיפ בנייה", "1080×1350 · טכניקה אחת בכל פעם",
     lambda k: f'<img class="tall" src="{B(IMG[k]["tip"])}" alt="פוסט טיפ בנייה, כיוון {k}">')
page("meetup", "פוסט: מפגש הקהילה הבא", "1080×1350 · תבנית עם תאריך, שעה, מקום ומה מביאים",
     lambda k: f'<img class="tall" src="{B(IMG[k]["post"])}" alt="פוסט מפגש קהילה, כיוון {k}">')
page("event", "קאבר לאירוע בפייסבוק", "1920×1005 · לאירועים שנפתחים בתוך הקבוצה",
     lambda k: f'<img class="wide" src="{B(IMG[k]["event"])}" alt="קאבר לאירוע, כיוון {k}">')
page("next", "בוחרים כיוון אחד", "ואז מכינים את הערכה המלאה: קבצי לוגו, אייקונים ועוד סדרות פוסטים",
     lambda k: f'<div class="tile">{lock(k, LH[k], DIR[k]["lock_alt"])}</div>', "paper")

for sid, html in slides:
    open(os.path.join(R, "slides", sid + ".html"), "w").write(html)

deck = {"v": 5, "createdOnFiles": {"v": 1, "at": "2026-12-20T09:39:52Z"}, "lists": "css",
        "format": {"v": 1, "shared": ["project/deck.css"]}, "title": "AFOL-IL – זהות ויזואלית",
        "order": [s for s, _ in slides], "cover": "cover",
        "faces": {"rubik": {"family": "Rubik", "href": "https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700&display=swap"}},
        "designSystems": []}
json.dump(deck, open(os.path.join(R, "deck.json"), "w"), ensure_ascii=False, indent=1)

css = """section { padding:112px 128px; box-sizing:border-box; font-family:'Rubik', Arial, sans-serif; color:#17181C; background:#F4F2EC; display:flex; flex-direction:column; }
section.light { background:#F4F2EC; }
section.paper { background:#E8E4DA; }
h2 { font-size:60px; line-height:1.1; font-weight:700; margin:0; }
.sub { font-size:28px; line-height:1.4; color:#5A574F; margin:16px 0 0; }
.head { margin-bottom:auto; }
.row { display:grid; grid-template-columns:repeat(3, 1fr); gap:48px; align-items:end; margin-bottom:auto; margin-top:48px; }
.col { display:flex; flex-direction:column; align-items:center; }
.cell { width:100%; display:flex; align-items:center; justify-content:center; }
.lab { font-size:28px; color:#17181C; margin:24px 0 0; }
.lab b { color:#B81F1A; }
.tile { width:100%; height:420px; background:#FFFFFF; border-radius:20px; display:flex; align-items:center; justify-content:center; }
.round { width:440px; height:440px; border-radius:50%; object-fit:cover; }
.wide { width:100%; aspect-ratio:1640/856; object-fit:cover; border-radius:8px; }
.tall { height:640px; aspect-ratio:1080/1350; object-fit:cover; border-radius:8px; }
"""
open(os.path.join(R, "deck.css"), "w").write(css)
print(len(slides), "slides")
