"""Week of Monday 14 December 2026: feed slides and Pinterest pins (first daily week).

Run from anywhere: python3 weeks/2026-12-14/build.py
Writes JPEG (q92) into media/2026-12-14/ and a manifest.json beside them.
The Monday Reel (D, the Beacon) is made by weeks/2026-12-14/reel.py.
Three feed posts and seven pins built for Nov 23 and never posted are copied in.
Quote sources:
  Plato, Timaeus 47d (Jowett, 1871), https://sourcelibrary.org/q/BeqYUOswGqYzFfFK4Fo
  Macrobius, Commentary on the Dream of Scipio II.3, p. 593, https://sourcelibrary.org/q/Bh4JidBMyNOVLnhiKjt
"""
import math, pathlib, json, shutil, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
F = (REPO / "engine/node_modules/@fontsource").resolve()
OUT = REPO / "media/2026-12-14"; OUT.mkdir(parents=True, exist_ok=True)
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

# ================================================================ FEED
posts = []

def stepdiv(n, h, t, line):
    return f"""<div style="display:flex;gap:40px;text-align:left;padding:30px 0;border-bottom:1px solid {line}">
<div style="font-family:Corm;font-size:84px;width:70px;opacity:.6;line-height:1">{n}</div>
<div><div class="it" style="font-size:50px">{h}</div><div class="b" style="font-size:35px;margin-top:10px;opacity:.8">{t}</div></div></div>"""


def wave(cycles, col, w=760, h=120, sw=3):
    pts = " ".join(f"{x:.1f},{h/2 - (h/2-8)*math.sin(2*math.pi*cycles*x/w):.1f}" for x in range(0, w+1, 2))
    return f'<svg width="{w}" height="{h}" style="display:block"><polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{sw}"/></svg>'

def pair(lo, hi, clo, chi, w=760, h=110):
    """Two waves, one above the other, with a fine rule wherever both begin a cycle together (every unit)."""
    units = 2
    rules = "".join(f'<div style="position:absolute;left:{w*u/units-1:.0f}px;top:-14px;bottom:-14px;width:2px;background:currentColor;opacity:.22"></div>' for u in range(units+1))
    return f'<div style="position:relative;width:{w}px">{rules}{wave(hi*units, chi, w, h, 4)}<div style="height:26px"></div>{wave(lo*units, clo, w, h, 4)}</div>'

# ================================================================ FEED
posts = []
OLDM = json.loads((REPO / "media/2026-11-23/manifest.json").read_text())
OLDF = {p["key"]: p for p in OLDM["feed"]}
def reuse_feed(key):  # a feed post built for Nov 23 and never posted
    p = OLDF[key]
    for fn in p["files"]: shutil.copy(REPO / f"media/2026-11-23/{fn}", OUT / fn)
    posts.append({k: v for k, v in p.items() if k != "files"} | {"slides": None, "files": p["files"]})

bk, wt = "#111", "#fff"
def voices(key, roman, q, src, who, now, ig, fb, qsize=84):
    posts.append(dict(key=key, series="Ancient Voices", title=f"Ancient Voices {roman}: {key.capitalize()}", slides=[
     page(f"""<div class="fr"><div class="eye" style="margin-bottom:70px">Ancient voices · {roman}</div>
<div class="it" style="font-size:{qsize}px;line-height:1.18">“{q}”</div>
<div class="eye" style="margin-top:70px">{src}</div></div>""", bk, wt),
     page(f"""<div class="fr"><div class="eye" style="margin-bottom:60px">Who said it</div><div class="body" style="font-size:60px">{who}</div></div>""", bk, wt, "2 / 4"),
     page(f"""<div class="fr"><div class="eye" style="margin-bottom:60px">What it means now</div><div class="body" style="font-size:62px">{now}</div></div>""", bk, wt, "3 / 4"),
     CTA(bk, wt)], ig=ig, fb=fb))

# ---- Tue Dec 15: The Notes, the Beacon (built for Nov 23, never posted)
reuse_feed("beacon")

# ---- Wed Dec 16: Ancient Voices III, Plato, Timaeus 47d (Jowett 1871, public domain; our short rendering)
_c = """“Harmony was given to us by the Muses, to bring the soul back into tune with itself.” Plato, Timaeus, c. 360 BC

Plato wrote that harmony moves the way the soul moves, so it was given to us not for idle pleasure, but to set an untuned soul back in order.

What do you play when you feel out of tune? Find your chord · """
voices("plato", "III", "Harmony was given to us by the Muses, to bring the soul back into tune with itself.",
 'Plato · <i style="text-transform:none;letter-spacing:.05em;font-family:EBI">Timaeus</i> · c. 360 BC',
 "In the <span class=\"it\">Timaeus</span>, Plato wrote that harmony moves the way the soul moves. So it was not given to us for idle pleasure, but to set an untuned soul back in order.",
 "When you feel out of tune, a piece of music can bring you back to yourself. Plato said so twenty-four centuries ago.",
 _c + "link in bio", _c + "thesoulchords.com", 80)

# ---- Thu Dec 17: The Twelve on a hard day (built for Nov 23, never posted)
reuse_feed("hardday")

# ---- Fri Dec 18: Harmonize, the Keystone + the Portal (built for Nov 23, never posted)
reuse_feed("harmonize_kp")

# ---- Sat Dec 19: Chord Geometry feature 2, the Augmented
AU = ["wildling", "wayshower", "alchemist"]
mini = lambda tri, a: f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">{ring(196, lit=tri, tri=tri, sw=1.1)}<div class="it" style="font-size:28px">{a}</div></div>'
AUGS = [(["wildling","wayshower","alchemist"],"C · E · G♯"),(["keystone","noble","architect"],"C♯ · F · A"),
        (["beacon","mirror","activator"],"D · F♯ · A♯"),(["manifestor","visionary","portal"],"D♯ · G · B")]
_c = """Chord Geometry: the Augmented

Three notes, each four semitones from the next: a perfect triangle that splits the octave into three equal parts. No note leans on another, so the chord floats, bright and a little unresolved. There are only four of them.

What geometry is your chord? Find your chord · """
posts.append(dict(key="augmented", series="Chord Geometry", title="Chord Geometry: the Augmented", slides=[
 page(f"""<div class="fr"><div class="eye">Chord geometry · the thirteen</div>
<div style="margin:46px 0 30px">{ring(480, lit=AU, tri=AU, sw=1.6)}</div>
<div class="h1" style="font-size:124px">The Augmented</div>
<div class="it" style="font-size:52px;margin-top:16px">three notes, evenly spaced</div></div>"""),
 page(f"""<div class="fr"><div class="body">Three notes, each four semitones from the next. On the circle of twelve they make a perfect triangle, splitting the octave into three equal parts.</div>
<div class="eye" style="margin-top:60px">C · E · G♯ &nbsp; · &nbsp; 264 · 332.62 · 419.08 Hz</div></div>""", n="2 / 5"),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">In sound</div>
<div class="body">No note leans on another, so the chord never quite comes home. It floats, bright and suspended, like a question held in the air.</div></div>""", n="3 / 5"),
 page(f"""<div class="fr"><div class="eye" style="margin-bottom:40px">Only four, in all twelve notes</div>
<div style="display:grid;grid-template-columns:repeat(2,auto);gap:10px 60px">{''.join(mini(t, a) for t, a in AUGS)}</div>
<div class="body" style="font-size:48px;margin-top:44px">Turn the triangle one step and a new chord appears. Turn it four steps and you are home again.</div></div>""", n="4 / 5"),
 page(f"""<div class="fr"><div class="body" style="font-size:58px">Perfect balance has its own music: open, bright, and always a little unresolved.</div>
<div class="it" style="font-size:62px;margin-top:70px">What geometry is your chord?</div>
<div class="eye" style="margin-top:56px">Find your chord · link in bio</div></div>""", n="5 / 5")],
 ig=_c + "link in bio", fb=_c + "thesoulchords.com"))

# ---- Sun Dec 20: Ancient Voices IV, Macrobius, Commentary on the Dream of Scipio II.3 (our rendering from the Latin)
_c = """“Every soul is captivated by musical sounds.” Macrobius, c. 430

Macrobius noticed that every people on earth sings, the refined and the plain alike. Whatever language you speak, you have sung. It may be the oldest thing we share.

What is the first song you remember? Find your chord · """
voices("macrobius", "IV", "Every soul is captivated by musical sounds.",
 'Macrobius · <i style="text-transform:none;letter-spacing:.05em;font-family:EBI">Commentary on the Dream of Scipio</i> · c. 430',
 "Around 430, the Roman writer Macrobius explained Cicero’s <span class=\"it\">Dream of Scipio</span>, where the heavens themselves make music. Every people on earth sings, he noticed, the refined and the plain alike.",
 "Whatever language you speak, you have sung. It may be the oldest thing we share.",
 _c + "link in bio", _c + "thesoulchords.com", 96)

# ================================================================ PINS (two a day, Dec 14 to Dec 20, 9:10 am and 8:10 pm)
PINS = []
def when(pin, slot): pin["slot"] = slot; return pin
THREAD = {k[0]: t for k, t in zip(N, ["Kinship with the Earth","Home and belonging","Radiance and joy","Connection, the weaving of threads",
 "The courage to go first","Peace for all beings","Love reflected","Seeing what’s possible","Transformation, power held with integrity","The order that lets energy flow",
 "Permission to be who you are","Passage between worlds"])}
lc = lambda t: t[0].lower() + t[1:]
DESC = {
 "manifestor": "The Manifestor weaves the threads of connection that let good things happen: they know who should meet whom and what belongs where. Its colour is #C4A15A, and its note is D♯ at 313.96 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
 "activator": "The Activator ignites others simply by being fully themselves, and gives everyone near them permission to do the same. Its colour is #A35C7A, and its note is A♯ at 470.40 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
}
def palette_pin(slug, line, slot):
    k = N[IDX[slug]]
    PINS.append(when(dict(key=f"pin_palette_{slug}", board="The 12 Soul Archetypes", link=f"{SITE}/note/{slug}",
     html=pin_page(f"""<div class="eye">Soul archetype palette · {k[2]} · {k[3]} Hz</div>
<div class="t" style="font-size:112px;margin-top:40px">The {k[1]}</div>
<div class="it" style="font-size:46px;margin-top:18px">{THREAD[slug]}</div>
<div style="width:560px;height:560px;border-radius:50%;background:{k[4]};margin-top:60px;display:flex;align-items:center;justify-content:center;flex-direction:column;color:{k[5]}">
<div style="font-family:Fig;font-size:30px;letter-spacing:.2em">{k[4]}</div>
<div style="font-family:Corm;font-size:40px;margin-top:10px">{k[2]} · {k[3]} Hz</div></div>
<div class="b" style="font-size:38px;margin-top:56px;max-width:760px">{line}</div>""", IVORY, INK, f"Hear the {k[1]} · thesoulchords.com"),
     title=(f"The {k[1]} soul archetype colour palette: {lc(THREAD[slug])}, {k[2]} at {k[3]} Hz" if len(THREAD[slug]) < 30 else f"The {k[1]} soul archetype palette: {lc(THREAD[slug])}, {k[2]} at {k[3]} Hz"),
     desc=DESC[slug]), slot))

def quote_pin(key, q, who, title, desc, slot, size=72):
    PINS.append(when(dict(key=key, board="Ancient Wisdom Quotes", link=SITE, title=title, desc=desc,
     html=pin_page(f"""<div style="flex:1"></div><div class="it" style="font-size:150px;line-height:.5;opacity:.5">“</div>
<div class="it" style="font-size:{size}px;line-height:1.22;margin-top:30px">{q}</div>
<div style="width:80px;height:2px;background:#fff;opacity:.6;margin:56px auto 40px"></div>
<div class="eye">{who}</div><div style="flex:1"></div>""", BLACK, "#fff", "thesoulchords.com")), slot))

ln = "rgba(0,0,0,.12)"; ln2 = "rgba(255,255,255,.14)"
OLD = {p["key"]: p for p in OLDM["pins"]}
def reuse(key, slot, **kw):  # a pin made for Nov 23 and never posted
    shutil.copy(REPO / f"media/2026-11-23/{key}.jpg", OUT / f"{key}.jpg")
    PINS.append(OLD[key] | kw | {"slot": slot, "html": None})

# 1 Mon am: ritual, hum one note
reuse("pin_ritual_hum", "2026-12-14T09:10")

# 2 Mon pm: ritual, a dawn sound ritual with the week's note
PINS.append(when(dict(key="pin_ritual_dawn", board="Morning Rituals", link=f"{SITE}/note/beacon",
 html=pin_page(f"""<div class="eye">Morning ritual · one minute</div>
<div class="t" style="font-size:96px;margin-top:34px">Wake to one note<br><span class="it" style="font-size:84px">in four breaths</span></div>
<div style="margin-top:30px">{ring(220, lit=['beacon'], stroke='#fff', quiet='rgba(255,255,255,.3)')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln2}">
{stepdiv(1,"Before the phone","Sit up, feet on the floor, eyes still soft.",ln2)}
{stepdiv(2,"Play one note","This week, D: 296.33 Hz, the Beacon.",ln2)}
{stepdiv(3,"Breathe with it","Four slow breaths in and out as the sound swells.",ln2)}</div>""", BLACK, "#fff", "Hear the Beacon · thesoulchords.com"),
 title="Wake to one note in four breaths: a one-minute morning sound ritual before your phone",
 desc="A one-minute morning ritual: before you pick up your phone, sit up, play a single note, and breathe with it four times as the sound swells and fades. This week’s note is D at 296.33 Hz, the Beacon. The Pythagoreans began each day with a gentle melody; this is the smallest version of it."), "2026-12-14T20:10"))

# 3 Tue am: palette, the Beacon
reuse("pin_palette_beacon", "2026-12-15T09:10")
# 4 Tue pm: palette, the Manifestor
palette_pin("manifestor", "They know who should meet whom, and what belongs where.", "2026-12-15T20:10")
# 5 Wed am: quote, Boethius on the forge
reuse("pin_quote_forge", "2026-12-16T09:10")
# 6 Wed pm: quote, Plato (the day's Ancient Voices)
reuse("pin_quote_plato", "2026-12-16T20:10")
# 7 Thu am: which one are you, on a hard day
reuse("pin_which_hard_day", "2026-12-17T09:10")

# 8 Thu pm: which one are you, in winter
winter = {"wildling":"knows which birds stayed for winter","keystone":"keeps the kettle on and the door open","beacon":"puts the lights up first",
 "manifestor":"makes sure no one spends the holiday alone","wayshower":"first footprints in the new snow","noble":"clears the neighbour’s walk at dawn",
 "mirror":"asks how you really are, on the longest night","visionary":"already dreaming of what spring could be","alchemist":"one visit, and the house feels lighter",
 "architect":"knows where the candles and blankets are","activator":"wears the loud scarf, then so does everyone","portal":"watches the snow and returns with an idea"}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.12);text-align:left">
<span style="width:22px;height:22px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:200px;flex:none">{n[1]}</span>
<span class="it" style="font-size:29px;opacity:.82;white-space:nowrap">{winter[n[0]]}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_which_winter", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Which one are you?</div>
<div class="t" style="font-size:84px;margin-top:28px">The 12 soul archetypes<br><span class="it" style="font-size:72px">in winter</span></div>
<div style="width:100%;margin-top:40px;border-top:1px solid rgba(255,255,255,.12)">{rows}</div>""", BLACK, "#fff", "Find your chord · thesoulchords.com"),
 title="Which soul archetype are you in winter? The 12 soul notes on the longest nights",
 desc="One knows which birds stayed for winter, one keeps the kettle on and the door open, one clears the neighbour’s walk before anyone wakes. Twelve soul archetypes, twelve notes of the octave, twelve ways love moves through the darkest weeks of the year. Which one are you? Find your soul chord, free."), "2026-12-17T20:10"))

# 9 Fri am: Harmonize, the Keystone + the Portal (the day's pairing)
reuse("pin_harmonize_kp", "2026-12-18T09:10")

# 10 Fri pm: reference chart, how long is each sound wave
rows = "".join(f"""<div style="display:flex;align-items:center;gap:24px;padding:9px 0;border-bottom:1px solid rgba(0,0,0,.1);text-align:left">
<span style="width:26px;height:26px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:40px;width:60px;flex:none">{n[2]}</span>
<span class="it" style="font-size:34px;flex:1">{n[3]} Hz</span>
<span style="height:6px;background:{n[4]};width:{343/float(n[3])*300:.0f}px;border-radius:3px;flex:none"></span>
<span style="font-family:Corm;font-size:40px;width:120px;text-align:right">{343/float(n[3])*100:.0f} cm</span></div>""" for n in N)
PINS.append(when(dict(key="pin_chart_wavelengths", board="Sound and the Soul", link=SITE,
 html=pin_page(f"""<div class="eye">A reference chart</div>
<div class="t" style="font-size:84px;margin-top:22px">How long is a note?<br><span class="it" style="font-size:62px">the 12 sound waves, measured</span></div>
<div style="width:100%;margin-top:28px;border-top:1px solid rgba(0,0,0,.1)">{rows}</div>
<div class="b" style="font-size:29px;margin-top:22px;opacity:.75">In air at 20 °C, sound travels about 343 metres a second. Divide by the frequency, and you have the length of one wave.</div>""", IVORY, INK, "thesoulchords.com"),
 title="How long is a sound wave? The 12 notes of the octave and their wavelengths in centimetres",
 desc="Every note is a wave with a length you could measure with a tape: C at 264 Hz is about 130 cm long in air, B at 498.37 Hz about 69 cm. Sound travels about 343 metres a second at 20 °C; divide by the frequency and you have the wavelength. A simple reference chart for sound, music and the twelve soul notes."), "2026-12-18T20:10"))

# 11 Sat am: Chord Geometry, the Augmented re-made tall
PINS.append(when(dict(key="pin_geometry_augmented", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Chord geometry · the thirteen</div>
<div class="t" style="font-size:112px;margin-top:30px">The Augmented</div>
<div class="it" style="font-size:52px;margin-top:12px">three notes, evenly spaced</div>
<div style="margin-top:30px">{ring(560, lit=AU, tri=AU, sw=1.6, quiet='#CFCFCF')}</div>
<div class="b" style="font-size:40px;margin-top:20px;max-width:800px">Each note four semitones from the next: a perfect triangle that splits the octave in three, and a bright chord that floats, never quite home.</div>""", IVORY, INK, "Find your chord · thesoulchords.com"),
 title="The Augmented chord geometry: a perfect triangle on the circle of twelve notes, C, E and G♯",
 desc="One of the 13 chord geometries: the Augmented, three notes each four semitones apart, like C, E and G♯ at 264, 332.62 and 419.08 Hz. On the circle of twelve it is a perfect triangle that splits the octave into three equal parts, and there are only four of them. What geometry is your soul chord?"), "2026-12-19T09:10"))

# 12 Sat pm: palette, the Portal
reuse("pin_palette_portal", "2026-12-19T20:10")

# 13 Sun am: quote, Macrobius on the Muses (Commentary II.3, p. 593: https://sourcelibrary.org/q/Bh4JidBMyNOVLnhiKjt)
quote_pin("pin_quote_muses", "The Muses are the song of the world.", "Macrobius · on the Dream of Scipio · c. 430",
 "“The Muses are the song of the world.” Macrobius on music and the cosmos",
 "Macrobius wrote that the Muses are the song of the cosmos, and that the old Latin name for them, Camenae, comes from canere, to sing. Ancient wisdom on the music of the spheres and the sound of the soul, c. 430.",
 "2026-12-20T09:10", 96)

# 14 Sun pm: palette, the Activator
palette_pin("activator", "Something they said years ago still changes people. Often they don’t remember saying it.", "2026-12-20T20:10")

# ================================================================ RENDER
# ================================================================ RENDER
manifest = {"feed": [], "pins": []}
tmp = pathlib.Path(tempfile.mkdtemp())
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for post in posts:
        if post["slides"] is None:
            manifest["feed"].append({k: v for k, v in post.items() if k != "slides"}); continue
        files = []
        for j, html in enumerate(post["slides"], 1):
            f = tmp / f"{post['key']}_{j:02d}.html"; f.write_text(html)
            pg.goto(f.as_uri()); pg.wait_for_timeout(250)
            name = f"{post['key']}_{j:02d}.jpg"
            pg.screenshot(path=str(OUT / name), type="jpeg", quality=92); files.append(name)
        manifest["feed"].append({k: v for k, v in post.items() if k != "slides"} | {"files": files})
    pg = b.new_page(viewport={"width": 1000, "height": 1500})
    for pin in PINS:
        if pin["html"]:
            f = tmp / f"{pin['key']}.html"; f.write_text(pin["html"])
            pg.goto(f.as_uri()); pg.wait_for_timeout(300)
            over = pg.evaluate("(()=>{const a=document.querySelector('.f'),u=document.querySelector('.url').getBoundingClientRect().top;return [Math.max(...[...a.children].map(e=>e.getBoundingClientRect().bottom))-u, a.scrollWidth-1000]})()")
            if over[0] > -10 or over[1] > 0: print("CHECK overflow", pin["key"], over)
            pg.screenshot(path=str(OUT / f"{pin['key']}.jpg"), type="jpeg", quality=92)
        manifest["pins"].append({k: v for k, v in pin.items() if k != "html"} | {"file": f"{pin['key']}.jpg"})
    b.close()
_r = """The Pythagoreans played a gentle melody at dawn, so the soul could leave sleep and meet the day well-tuned.

This week, one note: D, the Beacon, 296.33 Hz. Breathe with it for one minute as the light comes up, before the day asks anything of you. What does your morning sound like?

Find your chord · """
manifest["reel"] = {"file": "media/attunements/morning_attunement_D_beacon.mp4", "ig": _r + "link in bio", "fb": _r + "thesoulchords.com/note/beacon"}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
print(sum(len(m["files"]) for m in manifest["feed"]), "slides,", len(PINS), "pins")
