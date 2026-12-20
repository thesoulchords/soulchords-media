"""Week of Monday 21 December 2026: feed slides and Pinterest pins.

Run from anywhere: python3 weeks/2026-12-21/build.py
Writes JPEG (q92) into media/2026-12-21/ and a manifest.json beside them.
The week of Dec 14 was built but never approved or posted, so its seven feed posts,
its Reel (D, the Beacon) and eight of its pins are carried into this week unchanged.
Five new pins: winter solstice ritual, Wildling palette, the twelve as gift-givers,
twelve days of sound, the six distances between two notes.
Quote sources (carried posts and pins):
  Plato, Timaeus 47d (Jowett, 1871), https://sourcelibrary.org/q/BeqYUOswGqYzFfFK4Fo
  Macrobius, Commentary on the Dream of Scipio II.3, p. 593, https://sourcelibrary.org/q/Bh4JidBMyNOVLnhiKjt
"""
import math, pathlib, json, shutil, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
F = (REPO / "engine/node_modules/@fontsource").resolve()
OUT = REPO / "media/2026-12-21"; OUT.mkdir(parents=True, exist_ok=True)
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



# ================================================================ FEED (carried from the unposted week of Dec 14)
PREV = json.loads((REPO / "media/2026-12-14/manifest.json").read_text())
posts = []
for p in PREV["feed"]:
    for fn in p["files"]: shutil.copy(REPO / f"media/2026-12-14/{fn}", OUT / fn)
    posts.append({k: v for k, v in p.items() if k not in ("slides", "slot")})
DAYS = ["2026-12-22", "2026-12-23", "2026-12-24", "2026-12-25", "2026-12-26", "2026-12-27"]
for p, d in zip(posts, DAYS): p["day"] = d

# ================================================================ PINS (two a day, Dec 21 to Dec 27, 9:10 am and 8:10 pm)
PINS = []
def when(pin, slot): pin["slot"] = slot; return pin
OLDP = {p["key"]: p for p in PREV["pins"]}
def carry(key, slot):  # a pin made for Dec 14 and never posted
    shutil.copy(REPO / f"media/2026-12-14/{key}.jpg", OUT / f"{key}.jpg")
    PINS.append({k: v for k, v in OLDP[key].items() if k not in ("file", "slot")} | {"slot": slot, "html": None})
ln2 = "rgba(255,255,255,.14)"

THREAD = {k[0]: t for k, t in zip(N, ["Kinship with the Earth","Home and belonging","Radiance and joy","Connection, the weaving of threads",
 "The courage to go first","Peace for all beings","Love reflected","Seeing what’s possible","Transformation, power held with integrity","The order that lets energy flow",
 "Permission to be who you are","Passage between worlds"])}

# 1 Mon am: NEW ritual, the shortest day
FIFTH = ["wildling", "visionary"]
PINS.append(when(dict(key="pin_ritual_solstice", board="Morning Rituals", link=SITE,
 html=pin_page(f"""<div class="eye">Morning ritual · the winter solstice</div>
<div class="t" style="font-size:94px;margin-top:34px">On the shortest day,<br><span class="it" style="font-size:84px">wake with sound</span></div>
<div style="margin-top:30px">{ring(220, lit=FIFTH, stroke='#fff', quiet='rgba(255,255,255,.3)')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln2}">
{stepdiv(1,"In the dark","Before the lights, sit up and let your eyes stay soft.",ln2)}
{stepdiv(2,"Play the open fifth","C and G together: 264 and 395.56 Hz.",ln2)}
{stepdiv(3,"Wait for the light","Breathe with the sound until the window begins to pale.",ln2)}</div>""", BLACK, "#fff", "thesoulchords.com"),
 title="A winter solstice morning ritual: wake with sound on the shortest day of the year",
 desc="A quiet sound ritual for the winter solstice. Before you turn on the lights, sit up, play the open fifth, C and G at 264 and 395.56 Hz, and breathe with it until the window begins to pale. The Pythagoreans began each day with a gentle melody; from the solstice on, the days grow longer."), "2026-12-21T09:10"))

# 2 Mon pm: carried, wake to one note (the Beacon)
carry("pin_ritual_dawn", "2026-12-21T20:10")
# 3 Tue am: carried, palette the Beacon (the day's note)
carry("pin_palette_beacon", "2026-12-22T09:10")

# 4 Tue pm: NEW palette, the Wildling (the only note without a palette pin)
k = N[IDX["wildling"]]
PINS.append(when(dict(key="pin_palette_wildling", board="The 12 Soul Archetypes", link=f"{SITE}/note/wildling",
 html=pin_page(f"""<div class="eye">Soul archetype palette · {k[2]} · {k[3]} Hz</div>
<div class="t" style="font-size:112px;margin-top:40px">The {k[1]}</div>
<div class="it" style="font-size:46px;margin-top:18px">{THREAD['wildling']}</div>
<div style="width:560px;height:560px;border-radius:50%;background:{k[4]};margin-top:60px;display:flex;align-items:center;justify-content:center;flex-direction:column;color:{k[5]}">
<div style="font-family:Fig;font-size:30px;letter-spacing:.2em">{k[4]}</div>
<div style="font-family:Corm;font-size:40px;margin-top:10px">{k[2]} · {k[3]} Hz</div></div>
<div class="b" style="font-size:38px;margin-top:56px;max-width:760px">They live in rhythm with the seasons, and remind us we belong to something larger.</div>""", IVORY, INK, f"Hear the {k[1]} · thesoulchords.com"),
 title="The Wildling soul archetype colour palette: kinship with the Earth, C at 264 Hz",
 desc="The Wildling feels the land and its creatures as kin, not scenery, and lives in rhythm with the seasons. Its colour is #74854A, and its note is C at 264 Hz, the first of the twelve. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord."), "2026-12-22T20:10"))

# 5 Wed am / 6 Wed pm: carried quotes, Plato (the day's Ancient Voices) and Boethius at the forge
carry("pin_quote_plato", "2026-12-23T09:10")
carry("pin_quote_forge", "2026-12-23T20:10")

# 7 Thu am: NEW which one are you, as gift-givers
gifts = {"wildling":"gives something they grew, or a long walk outside","keystone":"gives you a seat at their table, every year","beacon":"gives the toast that makes the whole room glow",
 "manifestor":"gives the introduction that changes your year","wayshower":"gives the gift nobody had thought of yet","noble":"makes sure the one left out gets a gift too",
 "mirror":"gives the thing you mentioned once, months ago","visionary":"gives you a journal for who you are becoming","alchemist":"arrives, and the whole room settles",
 "architect":"gives the shelf, built, level and labelled","activator":"gives the bold scarf, and you actually wear it","portal":"gives something no one has seen before"}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.12);text-align:left">
<span style="width:22px;height:22px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:200px;flex:none">{n[1]}</span>
<span class="it" style="font-size:28px;opacity:.82;white-space:nowrap">{gifts[n[0]]}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_which_gifts", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Which one are you?</div>
<div class="t" style="font-size:84px;margin-top:28px">The 12 soul archetypes<br><span class="it" style="font-size:72px">as gift-givers</span></div>
<div style="width:100%;margin-top:40px;border-top:1px solid rgba(255,255,255,.12)">{rows}</div>""", BLACK, "#fff", "Find your chord · thesoulchords.com"),
 title="Which soul archetype are you as a gift-giver? The 12 soul notes at the holidays",
 desc="One gives something they grew, one gives you a seat at their table every year, one remembers the thing you mentioned once, months ago. Twelve soul archetypes, twelve notes of the octave, twelve ways of giving. Which one are you? Find your soul chord, free."), "2026-12-24T09:10"))

# 8 Thu pm: NEW ritual, twelve days of sound (Dec 25 to Jan 5, one note each morning in pitch order)
import datetime as _dt
d0 = _dt.date(2026, 12, 25)
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:5px 0;border-bottom:1px solid rgba(0,0,0,.1);text-align:left">
<span style="font-family:Fig;font-size:24px;letter-spacing:.08em;width:120px;flex:none;opacity:.7">{(d0+_dt.timedelta(i)).strftime('%b %-d').upper()}</span>
<span style="width:26px;height:26px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:40px;width:64px;flex:none">{n[2]}</span>
<span class="it" style="font-size:34px;flex:1">{n[3]} Hz</span>
<span style="font-family:Corm;font-size:36px;opacity:.8">the {n[1]}</span></div>""" for i, n in enumerate(N))
PINS.append(when(dict(key="pin_ritual_twelve_days", board="Morning Rituals", link=SITE,
 html=pin_page(f"""<div class="eye">A morning ritual for the holidays</div>
<div class="t" style="font-size:80px;margin-top:18px">Twelve days,<br>twelve notes<br><span class="it" style="font-size:58px">one each morning, C to B</span></div>
<div style="width:100%;margin-top:28px;border-top:1px solid rgba(0,0,0,.1)">{rows}</div>
<div class="b" style="font-size:30px;margin-top:22px;opacity:.75">Play the day’s note for one minute before anything else. In twelve mornings, you have heard all twelve.</div>""", IVORY, INK, "thesoulchords.com"),
 title="Twelve days of sound: a morning ritual with one note for each of the twelve days of Christmas",
 desc="A gentle holiday morning ritual: from December 25 to January 5, play one note each morning for a minute before anything else, rising through the octave from C at 264 Hz to B at 498.37 Hz. In twelve mornings you have heard all twelve notes, and perhaps found the ones that sound like you."), "2026-12-24T20:10"))

# 9 Fri am: carried, Harmonize the Keystone + the Portal (the day's pairing)
carry("pin_harmonize_kp", "2026-12-25T09:10")

# 10 Fri pm: NEW reference chart, the six distances between two notes on the ring
DIST = [(1, "keystone", "semitone", "the closest rub"), (2, "beacon", "whole tone", "a step apart"), (3, "manifestor", "minor third", "tender"),
        (4, "wayshower", "major third", "bright"), (5, "noble", "perfect fourth", "open"), (6, "mirror", "tritone", "straight across")]
def pairring(other, size=190):
    c, r = size/2, size*0.40
    pt = lambda i: (c + r*math.cos(math.radians(-90+i*30)), c + r*math.sin(math.radians(-90+i*30)))
    (x1, y1), (x2, y2) = pt(0), pt(IDX[other])
    line = f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#141414" stroke-width="1.6"/>'
    return ring(size, lit=["wildling", other], sw=1.1).replace("</svg>", line + "</svg>")
cells = "".join(f"""<div style="display:flex;flex-direction:column;align-items:center">{pairring(o)}
<div style="font-family:Corm;font-size:38px;margin-top:2px">{s} {'step' if s == 1 else 'steps'} · <span class="it">{nm}</span></div>
<div style="font-family:Fig;font-size:22px;letter-spacing:.14em;text-transform:uppercase;opacity:.6;margin-top:4px">C + {N[IDX[o]][2]} · {feel}</div></div>""" for s, o, nm, feel in DIST)
PINS.append(when(dict(key="pin_chart_two_notes", board="Sound and the Soul", link=SITE,
 html=pin_page(f"""<div class="eye">A reference chart</div>
<div class="t" style="font-size:80px;margin-top:18px">How two notes meet<br><span class="it" style="font-size:60px">six distances on the ring</span></div>
<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:8px 60px;margin-top:24px">{cells}</div>
<div class="b" style="font-size:30px;margin-top:26px;opacity:.75">Every pair of notes is one of these six, turned around the ring.</div>""", IVORY, INK, "thesoulchords.com"),
 title="How two notes meet: the six intervals on the circle of twelve notes, a harmony reference chart",
 desc="Any two of the twelve notes sit one to six steps apart on the circle: a semitone, a whole tone, a minor third, a major third, a perfect fourth or the tritone straight across. Every pair is one of these six, turned around the ring. A simple reference chart for harmony, sound and the twelve soul notes."), "2026-12-25T20:10"))

# 11 Sat am / 12 Sat pm / 13 Sun am / 14 Sun pm: carried
carry("pin_geometry_augmented", "2026-12-26T09:10")
carry("pin_which_winter", "2026-12-26T20:10")
carry("pin_quote_muses", "2026-12-27T09:10")
carry("pin_palette_portal", "2026-12-27T20:10")

# ================================================================ RENDER
manifest = {"feed": [], "pins": []}
tmp = pathlib.Path(tempfile.mkdtemp())
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1000, "height": 1500})
    for pin in PINS:
        if pin["html"]:
            f = tmp / f"{pin['key']}.html"; f.write_text(pin["html"])
            pg.goto(f.as_uri()); pg.wait_for_timeout(300)
            over = pg.evaluate("(()=>{const a=document.querySelector('.f'),u=document.querySelector('.url').getBoundingClientRect().top;return [Math.max(...[...a.children].map(e=>e.getBoundingClientRect().bottom))-u, a.scrollWidth-1000, document.fonts.check('300 40px Corm'), document.fonts.check('italic 40px EBI')]})()")
            if over[0] > -10 or over[1] > 0 or not (over[2] and over[3]): print("CHECK", pin["key"], over)
            pg.screenshot(path=str(OUT / f"{pin['key']}.jpg"), type="jpeg", quality=92)
        manifest["pins"].append({k: v for k, v in pin.items() if k != "html"} | {"file": f"{pin['key']}.jpg"})
    b.close()
manifest["feed"] = posts
manifest["reel"] = PREV["reel"] | {"day": "2026-12-21"}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
print(sum(len(m["files"]) for m in posts), "slides,", len(PINS), "pins")
