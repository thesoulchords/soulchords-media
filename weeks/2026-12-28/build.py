"""Week of Monday 28 December 2026: feed slides and Pinterest pins.

Run from anywhere: python3 weeks/2026-12-28/build.py
Writes JPEG (q92) into media/2026-12-28/ and a manifest.json beside them.
The week of Dec 21 (itself carried from Dec 14) was built but never approved or posted.
Its Reel (D, the Beacon) and five of its feed posts are carried in unchanged.
Thursday is new: The Twelve on New Year's Eve (The Twelve on a hard day stays banked).
Pins: two new (the twelve at midnight, a first-dawn ritual for January 1), twelve never
posted before, carried from Dec 14 and Dec 21. Seasonal Dec 21 pins (solstice, gift-givers) retired.
Quote sources (carried posts and pins):
  Plato, Timaeus 47d (Jowett, 1871), https://sourcelibrary.org/q/BeqYUOswGqYzFfFK4Fo
  Macrobius, Commentary on the Dream of Scipio II.3, p. 593, https://sourcelibrary.org/q/Bh4JidBMyNOVLnhiKjt
"""
import math, pathlib, json, shutil, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
F = (REPO / "engine/node_modules/@fontsource").resolve()
OUT = REPO / "media/2026-12-28"; OUT.mkdir(parents=True, exist_ok=True)
SITE = "https://thesoulchords.com"

N = [  # pitch order C..B: slug, name, note, hz, colour, text colour on it
 ("wildling","Wildling","C","264","#74854A","#fff"),
 ("keystone","Keystone","C♯","279.70","#B06F57","#111"),
 ("beacon","Beacon","D","296.33","#D4935A","#111"),
 ("manifestor","Manifestor","D♯","313.96","#C4A15A","#111"),
 ("wayshower","Wayshower","E","332.62","#A9483A","#fff"),
 ("noble","Noble","F","352.40","#6E9C87","#111"),
 ("mirror","Mirror","F♯","373.36","#6F93AE","#111"),
 ("visionary","Visionary","G","395.56","#5B6591","#fff"),
 ("alchemist","Alchemist","G♯","419.08","#7E6A9A","#fff"),
 ("architect","Architect","A","444","#6E7780","#fff"),
 ("activator","Activator","A♯","470.40","#A35C7A","#fff"),
 ("portal","Portal","B","498.37","#5E9EA3","#111"),
]
IDX = {n[0]: i for i, n in enumerate(N)}

# ---------------------------------------------------------------- helpers (from engine/grid.py)
def ring(size, lit=(), stroke="#111", quiet="#D9D9D9", all_on=False, tri=None, dot=0.022, litdot=0.036, sw=1.4, mono=None):
    c, r = size/2, size*0.40
    pts = [(c + r*math.cos(math.radians(-90+i*30)), c + r*math.sin(math.radians(-90+i*30))) for i in range(12)]
    s = [f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}"><circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{stroke}" stroke-width="{sw}" opacity=".9"/>']
    if tri:
        p = " ".join(f"{pts[IDX[k]][0]:.1f},{pts[IDX[k]][1]:.1f}" for k in tri)
        s.append(f'<polygon points="{p}" fill="{stroke}" fill-opacity=".05" stroke="{stroke}" stroke-width="{sw*1.3}" stroke-linejoin="round"/>')
    for i, (x, y) in enumerate(pts):
        col = mono or N[i][4]; on = all_on or N[i][0] in lit
        if on:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size*litdot*2.2:.1f}" fill="{col}" opacity=".14"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{size*litdot:.1f}" fill="{col}"/>')
        else:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size*dot:.1f}" fill="{quiet}"/>')
    return "".join(s) + "</svg>"

FONTS = f"""
@font-face{{font-family:Corm;font-weight:300;src:url('{F}/cormorant-garamond/files/cormorant-garamond-latin-300-normal.woff2')}}
@font-face{{font-family:Corm;font-weight:300;font-style:italic;src:url('{F}/cormorant-garamond/files/cormorant-garamond-latin-300-italic.woff2')}}
@font-face{{font-family:Corm;font-weight:400;src:url('{F}/cormorant-garamond/files/cormorant-garamond-latin-400-normal.woff2')}}
@font-face{{font-family:Fig;font-weight:300;src:url('{F}/figtree/files/figtree-latin-300-normal.woff2')}}
@font-face{{font-family:Fig;font-weight:400;src:url('{F}/figtree/files/figtree-latin-400-normal.woff2')}}
@font-face{{font-family:EBI;font-style:italic;src:url('{F}/eb-garamond/files/eb-garamond-latin-400-italic.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
"""
BASE = FONTS + """
body{width:1080px;height:1350px;overflow:hidden;position:relative}
.fr{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:90px 110px 200px}
.eye{font-family:Fig;font-weight:400;font-size:22px;letter-spacing:.3em;text-transform:uppercase;opacity:.65}
.h1{font-family:Corm;font-weight:300;line-height:1.02}
.it{font-family:EBI;font-style:italic;text-wrap:balance}
.body{font-family:Corm;font-weight:300;font-size:56px;line-height:1.28;text-wrap:balance}
.sm{font-family:Fig;font-weight:300;font-size:30px;line-height:1.5}
.mark{position:absolute;bottom:70px;left:0;right:0;display:flex;justify-content:center;align-items:baseline;gap:.42em;font-family:Corm;font-weight:400;font-size:26px}
.mark span{letter-spacing:.3em;margin-right:-.3em}
.mark i{font-family:EBI;font-size:34px}
.num{position:absolute;top:70px;right:80px;font-family:Fig;font-size:20px;letter-spacing:.2em;opacity:.5}
"""

def page(body, bg="#fff", fg="#111", n=None):
    num = f'<div class="num">{n}</div>' if n else ""
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE}body{{background:{bg};color:{fg}}}</style></head><body>{num}{body}<div class='mark'><span>THE</span><i>Soul</i><span>CHORDS</span></div></body></html>"

CTA = lambda bg="#fff", fg="#111": page(f"""<div class="fr">
<div style="margin-bottom:60px">{ring(300, all_on=True, stroke=fg)}</div>
<div class="h1" style="font-size:92px">Every soul has a sound.</div>
<div class="it" style="font-size:66px;margin-top:14px">Listen to yours.</div>
<div class="eye" style="margin-top:64px">Find your chord · link in bio</div></div>""", bg, fg)

# pins (from engine/pins.py)
IVORY, INK, BLACK = "#F6F2EC", "#141414", "#0d0d0e"
PCSS = FONTS + """
body{width:1000px;height:1500px;overflow:hidden;position:relative}
.f{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;text-align:center;padding:110px 90px 190px}
.eye{font-family:Fig;font-size:22px;letter-spacing:.3em;text-transform:uppercase;opacity:.65}
.t{font-family:Corm;font-weight:300;line-height:1.02}
.it{font-family:EBI;font-style:italic;text-wrap:balance}
.b{font-family:Corm;font-weight:300;font-size:44px;line-height:1.32;text-wrap:balance}
.url{position:absolute;bottom:130px;left:0;right:0;text-align:center;font-family:Fig;font-size:24px;letter-spacing:.14em;opacity:.75}
.mark{position:absolute;bottom:62px;left:0;right:0;display:flex;justify-content:center;align-items:baseline;gap:.42em;font-family:Corm;font-weight:400;font-size:26px}
.mark span{letter-spacing:.3em;margin-right:-.3em}.mark i{font-family:EBI;font-size:34px}
"""
def pin_page(body, bg, fg, url):
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{PCSS}</style></head><body style='background:{bg};color:{fg}'>"
            f"<div class='f'>{body}</div><div class='url'>{url}</div><div class='mark'><span>THE</span><i>Soul</i><span>CHORDS</span></div></body></html>")


def stepdiv(n, h, t, line):
    return f"""<div style="display:flex;gap:40px;text-align:left;padding:30px 0;border-bottom:1px solid {line}">
<div style="font-family:Corm;font-size:84px;width:70px;opacity:.6;line-height:1">{n}</div>
<div><div class="it" style="font-size:50px">{h}</div><div class="b" style="font-size:35px;margin-top:10px;opacity:.8">{t}</div></div></div>"""


# ================================================================ FEED
PREV = json.loads((REPO / "media/2026-12-21/manifest.json").read_text())
FEED = {p["key"]: p for p in PREV["feed"]}
posts = []
def carry_post(key, day):
    p = FEED[key]
    for fn in p["files"]: shutil.copy(REPO / f"media/2026-12-21/{fn}", OUT / fn)
    posts.append(dict(p) | {"day": day})

carry_post("beacon", "2026-12-29")
carry_post("plato", "2026-12-30")

# ---- Thu Dec 31: NEW The Twelve on New Year's Eve
nye = {
 "wildling":"Slips outside before midnight to look up at the stars, and comes back in with cold cheeks.",
 "keystone":"Is hosting. Again. Everyone knows whose door to come to on the last night of the year.",
 "beacon":"Leads the countdown, loudest of all, and the whole room joins in.",
 "manifestor":"Makes sure the two people who should meet are standing side by side at midnight.",
 "wayshower":"First on the dance floor. First into the cold water on New Year’s Day.",
 "noble":"Texts the friend who is alone tonight, and checks that the neighbour’s light is on.",
 "mirror":"Tells you, quietly, how much you’ve grown this year. You hadn’t seen it until now.",
 "visionary":"Can already see what next year could hold, and holds it for you until you can too.",
 "alchemist":"Walks into a tense room, and by eleven it has softened into laughter.",
 "architect":"Made the playlist, timed so the last song lands on the stroke of twelve.",
 "activator":"Wears the sequins. By midnight, so does everyone else.",
 "portal":"Stands in the open doorway at midnight, letting the new year in.",
}
slides = [page(f"""<div class="fr"><div>{ring(330, all_on=True)}</div><div class="eye" style="margin-top:58px">A series</div>
<div class="h1" style="font-size:112px;margin-top:22px">The twelve<br><span class="it" style="font-size:92px">on New Year’s Eve</span></div>
<div class="sm" style="margin-top:40px;color:#555">Same night, same midnight. Twelve ways love moves.</div>
<div class="eye" style="margin-top:60px;font-size:20px">Swipe →</div></div>""")]
for k, n in enumerate(N):
    slides.append(page(f"""<div class="fr"><div class="eye">{n[2]} · {n[3]} Hz</div>
<div style="margin-top:40px">{ring(240, lit=[n[0]])}</div>
<div class="h1" style="font-size:96px;margin-top:40px">The {n[1]}</div>
<div style="width:70px;height:2.5px;background:{n[4]};margin:38px auto 42px"></div>
<div class="body" style="font-size:52px">{nye[n[0]]}</div></div>""", n=f"{k+2:02d} / 14"))
slides.append(CTA())
NYE = dict(key="nye", series="The Twelve as…", title="The Twelve on New Year’s Eve", slides=slides, day="2026-12-31",
 ig="""The twelve on New Year’s Eve. Same night, same midnight, twelve ways love moves.

Which one are you when the clock strikes twelve?

Find your chord · link in bio""",
 fb="""The twelve on New Year’s Eve. Same night, same midnight, twelve ways love moves.

Which one are you when the clock strikes twelve?

Find your chord · thesoulchords.com""")
posts.append(NYE)

carry_post("harmonize_kp", "2027-01-01")
carry_post("augmented", "2027-01-02")
carry_post("macrobius", "2027-01-03")

# ================================================================ PINS (two a day, Dec 28 to Jan 3, 9:10 am and 8:10 pm)
PINS = []
def when(pin, slot): pin["slot"] = slot; return pin
OLDP = {p["key"]: (p, "2026-12-21") for p in PREV["pins"]}
for p in json.loads((REPO / "media/2026-12-14/manifest.json").read_text())["pins"]:
    OLDP.setdefault(p["key"], (p, "2026-12-14"))
def carry(key, slot):  # a pin made earlier and never posted
    p, wk = OLDP[key]
    shutil.copy(REPO / f"media/{wk}/{key}.jpg", OUT / f"{key}.jpg")
    PINS.append({k: v for k, v in p.items() if k not in ("file", "slot")} | {"slot": slot, "html": None})
ln2 = "rgba(255,255,255,.14)"

carry("pin_ritual_dawn", "2026-12-28T09:10")        # the week's note, the Beacon
carry("pin_ritual_twelve_days", "2026-12-28T20:10") # Dec 25 to Jan 5, still running
carry("pin_palette_beacon", "2026-12-29T09:10")
carry("pin_palette_wildling", "2026-12-29T20:10")
carry("pin_quote_plato", "2026-12-30T09:10")
carry("pin_chart_wavelengths", "2026-12-30T20:10")  # reference charts lead Pinterest

# Thu am: NEW which one are you, at midnight
mid = {"wildling":"steps outside to see the stars","keystone":"is hosting, again, and everyone comes","beacon":"leads the countdown, loudest",
 "manifestor":"makes sure the right two meet","wayshower":"is first on the dance floor","noble":"texts the friend who is alone tonight",
 "mirror":"tells you how much you’ve grown","visionary":"already sees what next year holds","alchemist":"softens the room by eleven",
 "architect":"timed the playlist to midnight","activator":"wears the sequins; soon, all do","portal":"opens the door to the new year"}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.12);text-align:left">
<span style="width:22px;height:22px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:200px;flex:none">{n[1]}</span>
<span class="it" style="font-size:28px;opacity:.82;white-space:nowrap">{mid[n[0]]}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_which_midnight", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Which one are you?</div>
<div class="t" style="font-size:84px;margin-top:28px">The 12 soul archetypes<br><span class="it" style="font-size:72px">at midnight</span></div>
<div style="width:100%;margin-top:40px;border-top:1px solid rgba(255,255,255,.12)">{rows}</div>""", BLACK, "#fff", "Find your chord · thesoulchords.com"),
 title="Which soul archetype are you on New Year’s Eve? The 12 soul notes at midnight",
 desc="One leads the countdown, one steps outside to see the stars, one texts the friend who is alone tonight, one opens the door to let the new year in. Twelve soul archetypes, twelve notes of the octave, twelve ways to cross into a new year. Which one are you? Find your soul chord, free."), "2026-12-31T09:10"))

# Thu pm: NEW ritual, the first dawn of the year
PINS.append(when(dict(key="pin_ritual_first_dawn", board="Morning Rituals", link=SITE,
 html=pin_page(f"""<div class="eye">Morning ritual · January 1</div>
<div class="t" style="font-size:94px;margin-top:34px">The first dawn<br><span class="it" style="font-size:80px">of the year</span></div>
<div style="margin-top:30px">{ring(220, all_on=True, stroke='#fff', quiet='rgba(255,255,255,.3)')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln2}">
{stepdiv(1,"Before anything else","Sit up in the first light, before the phone and the plans.",ln2)}
{stepdiv(2,"Play the twelve, C to B","One breath on each note, from 264 to 498.37 Hz.",ln2)}
{stepdiv(3,"Keep the one that calls","The note you want to hear again is yours for January.",ln2)}</div>""", BLACK, "#fff", "thesoulchords.com"),
 title="A New Year’s morning ritual with sound: choose one note for the year on the first dawn of January",
 desc="A gentle sound ritual for January 1. Before the phone and the plans, sit up in the first light and play the twelve notes of the octave, C to B, from 264 to 498.37 Hz, one breath on each. Notice the one you want to hear again, and keep it as your note for January. The Pythagoreans began each day with a gentle melody."), "2026-12-31T20:10"))

carry("pin_harmonize_kp", "2027-01-01T09:10")
carry("pin_chart_two_notes", "2027-01-01T20:10")
carry("pin_geometry_augmented", "2027-01-02T09:10")
carry("pin_which_winter", "2027-01-02T20:10")
carry("pin_quote_muses", "2027-01-03T09:10")
carry("pin_palette_portal", "2027-01-03T20:10")

# ================================================================ RENDER
manifest = {"feed": [], "pins": []}
tmp = pathlib.Path(tempfile.mkdtemp())
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for post in posts:
        if "slides" not in post: continue
        files = []
        for i, html in enumerate(post["slides"], 1):
            f = tmp / f"{post['key']}_{i:02d}.html"; f.write_text(html)
            pg.goto(f.as_uri()); pg.wait_for_timeout(300)
            ok = pg.evaluate("(()=>{const a=document.querySelector('.fr');return [a.scrollHeight<=1350&&a.scrollWidth<=1080, document.fonts.check('300 40px Corm'), document.fonts.check('italic 40px EBI'), document.fonts.check('300 30px Fig')]})()")
            if not all(ok): print("CHECK", post["key"], i, ok)
            fn = f"{post['key']}_{i:02d}.jpg"; pg.screenshot(path=str(OUT / fn), type="jpeg", quality=92); files.append(fn)
        post["files"] = files; del post["slides"]
    pg.set_viewport_size({"width": 1000, "height": 1500})
    for pin in PINS:
        if pin["html"]:
            f = tmp / f"{pin['key']}.html"; f.write_text(pin["html"])
            pg.goto(f.as_uri()); pg.wait_for_timeout(300)
            over = pg.evaluate("(()=>{const a=document.querySelector('.f'),u=document.querySelector('.url').getBoundingClientRect().top;return [Math.max(...[...a.children].map(e=>e.getBoundingClientRect().bottom))-u, a.scrollWidth-1000, Math.max(...[...document.querySelectorAll('.it')].map(e=>e.getBoundingClientRect().right))-1000, document.fonts.check('300 40px Corm'), document.fonts.check('italic 40px EBI')]})()")
            if over[0] > -10 or over[1] > 0 or over[2] > -90 or not (over[3] and over[4]): print("CHECK", pin["key"], over)
            pg.screenshot(path=str(OUT / f"{pin['key']}.jpg"), type="jpeg", quality=92)
        manifest["pins"].append({k: v for k, v in pin.items() if k != "html"} | {"file": f"{pin['key']}.jpg"})
    b.close()
manifest["feed"] = posts
manifest["reel"] = PREV["reel"] | {"day": "2026-12-28"}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
print(sum(len(m["files"]) for m in posts), "slides,", len(PINS), "pins")
