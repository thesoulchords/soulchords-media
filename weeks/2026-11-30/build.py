"""Week of Monday 30 November 2026: feed slides and Pinterest pins.

Run from anywhere: python3 weeks/2026-11-30/build.py
Writes JPEG (q92) into media/2026-11-30/ and a manifest.json beside them.
The Monday Reel is made by weeks/2026-11-30/reel.py (C sharp, the Keystone).
Quote sources: Iamblichus, Life of Pythagoras ch. XV (Taylor, 1818, public domain), p. 32,
  https://sourcelibrary.org/q/BhAuMHswnEb2cNZaVjN
"""
import math, pathlib, json, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
F = (REPO / "engine/node_modules/@fontsource").resolve()
OUT = REPO / "media/2026-11-30"; OUT.mkdir(parents=True, exist_ok=True)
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


# ---- Tue Dec 1: The Notes, the Mirror (text from engine/note_page.html)
s, name, note, hz, col, fg = N[IDX["mirror"]]
quiet = 'rgba(17,17,17,.28)' if fg == '#111' else 'rgba(255,255,255,.35)'
posts.append(dict(key="mirror", series="The Notes", title="The Notes: the Mirror", slides=[
 page(f"""<div class="fr"><div class="eye">One of the twelve · {note} · {hz} Hz</div>
<div style="margin:56px 0 50px">{ring(420, lit=[s], stroke=fg, quiet=quiet, mono=fg)}</div>
<div class="h1" style="font-size:120px">The {name}</div>
<div class="it" style="font-size:48px;margin-top:22px;max-width:760px">Love reflected</div></div>""", col, fg),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">In a life</div><div class="body">In a Mirror’s company, people see themselves more clearly than they can alone. Mirrors listen, gather and reflect what is true, and are often the friend everyone thinks out loud with.</div></div>""", col, fg, "2 / 4"),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">The growing edge</div><div class="body">Keeping their own sense of self intact, and asking who reflects them.</div></div>""", col, fg, "3 / 4"),
 page(f"""<div class="fr"><div class="h1" style="font-size:96px">Is the {name}<br>one of your three?</div>
<div class="it" style="font-size:62px;margin-top:30px">Listen to yours.</div>
<div class="eye" style="margin-top:70px">Find your chord · link in bio</div></div>""", col, fg)],
 ig="""The Mirror · F♯ · 373.36 Hz

Love reflected. In a Mirror’s company, people see themselves more clearly than they can alone. Their growing edge is keeping their own sense of self intact, and asking who reflects them.

Is the Mirror one of your three? Find your chord · link in bio""",
 fb="""The Mirror · F♯ · 373.36 Hz

Love reflected. In a Mirror’s company, people see themselves more clearly than they can alone. Their growing edge is keeping their own sense of self intact, and asking who reflects them.

Is the Mirror one of your three? Find your chord · thesoulchords.com/note/mirror"""))

# ---- Thu Dec 3: The Twelve as teachers
teach = {
 "wildling":"Holds class outside whenever the weather allows, and knows the name of every tree on the walk to school.",
 "keystone":"Knows who skipped breakfast and whose home is hard right now. The classroom feels like home.",
 "beacon":"Turns a spelling test into a small celebration. Even the shyest kid ends up laughing.",
 "manifestor":"Pairs the two students who need each other, then quietly finds the mentor, the books, the field trip.",
 "wayshower":"Started the school garden and the robotics club before anyone asked. Somebody had to go first.",
 "noble":"Makes sure every voice in the room is heard, especially the quiet one at the back.",
 "mirror":"Repeats your answer back to you, and suddenly you hear what you actually understood.",
 "visionary":"Sees the scientist in the kid who failed the test, and tells them so.",
 "alchemist":"Walks into a restless room after lunch, and somehow it settles.",
 "architect":"Lays the lesson out so clearly that the hard thing makes sense, one step at a time.",
 "activator":"Says one sentence in Grade 5 that a student still quotes at forty.",
 "portal":"Brings in a song, a poem, a question from nowhere, and the whole room opens.",
}
slides = [page(f"""<div class="fr"><div>{ring(330, all_on=True)}</div><div class="eye" style="margin-top:58px">A series</div>
<div class="h1" style="font-size:112px;margin-top:22px">The twelve<br><span class="it" style="font-size:96px">as teachers</span></div>
<div class="sm" style="margin-top:40px;color:#555">Same classroom. Same lesson. Twelve ways love moves.</div>
<div class="eye" style="margin-top:60px;font-size:20px">Swipe →</div></div>""")]
for k, n in enumerate(N):
    slides.append(page(f"""<div class="fr"><div class="eye">{n[2]} · {n[3]} Hz</div>
<div style="margin-top:40px">{ring(240, lit=[n[0]])}</div>
<div class="h1" style="font-size:96px;margin-top:40px">The {n[1]}</div>
<div style="width:70px;height:2.5px;background:{n[4]};margin:38px auto 42px"></div>
<div class="body" style="font-size:52px">{teach[n[0]]}</div></div>""", n=f"{k+2:02d} / 14"))
slides.append(CTA())
posts.append(dict(key="teachers", series="The Twelve as…", title="The Twelve as teachers", slides=slides,
 ig="""The twelve as teachers. Same classroom, same lesson, twelve ways love moves.

Which one taught you something you still carry?

Find your chord · link in bio""",
 fb="""The twelve as teachers. Same classroom, same lesson, twelve ways love moves.

Which one taught you something you still carry?

Find your chord · thesoulchords.com"""))

# ---- Sat Dec 5: Chord Geometry, the Cluster (first of the thirteen features)
CL = ["wildling", "keystone", "beacon"]
mini = lambda tri, a: f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">{ring(250, lit=tri, tri=tri, sw=1.2)}<div class="it" style="font-size:34px">{a}</div></div>'
posts.append(dict(key="cluster", series="Chord Geometry", title="Chord Geometry: the Cluster", slides=[
 page(f"""<div class="fr"><div class="eye">Chord geometry · the thirteen</div>
<div style="margin:46px 0 30px">{ring(480, lit=CL, tri=CL, sw=1.6)}</div>
<div class="h1" style="font-size:124px">The Cluster</div>
<div class="it" style="font-size:52px;margin-top:16px">three neighbours on the circle</div></div>"""),
 page(f"""<div class="fr"><div class="body">Three notes side by side, each a semitone from the next. On the circle of twelve they make the smallest triangle there is: a thin, bright sliver.</div>
<div class="eye" style="margin-top:60px">C · C♯ · D &nbsp; · &nbsp; 264 · 279.70 · 296.33 Hz</div></div>""", n="2 / 5"),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">In sound</div>
<div class="body">Played together, a cluster never quite settles. The notes rub and shimmer, a close, warm hum, like many voices singing almost the same note.</div></div>""", n="3 / 5"),
 page(f"""<div class="fr"><div class="eye" style="margin-bottom:40px">Twelve clusters, one from every note</div>
<div style="display:flex;gap:16px">{mini(['wildling','keystone','beacon'],'C · C♯ · D')}{mini(['noble','mirror','visionary'],'F · F♯ · G')}{mini(['architect','activator','portal'],'A · A♯ · B')}</div>
<div class="body" style="font-size:50px;margin-top:56px">The same geometry, turned around the ring. Each one has its own colour of closeness.</div></div>""", n="4 / 5"),
 page(f"""<div class="fr"><div class="body" style="font-size:58px">Close harmony is not a flaw. It is the sound of three notes near enough to sharpen one another.</div>
<div class="it" style="font-size:62px;margin-top:70px">What geometry is your chord?</div>
<div class="eye" style="margin-top:56px">Find your chord · link in bio</div></div>""", n="5 / 5")],
 ig="""Chord Geometry: the Cluster

Three notes side by side on the circle, each a semitone from the next. The smallest triangle on the ring and the closest harmony: a warm, rubbing shimmer that never quite settles.

What geometry is your chord? Find your chord · link in bio""",
 fb="""Chord Geometry: the Cluster

Three notes side by side on the circle, each a semitone from the next. The smallest triangle on the ring and the closest harmony: a warm, rubbing shimmer that never quite settles.

What geometry is your chord? Find your chord · thesoulchords.com"""))

# ================================================================ PINS (two a day, Nov 30 pm to Dec 6 pm)
PINS = []
def when(pin, slot): pin["slot"] = slot; return pin
THREAD = {k[0]: t for k, t in zip(N, ["Kinship with the Earth","Home and belonging","Radiance and joy","Connection, the weaving of threads",
 "The courage to go first","Peace for all beings","Love reflected","Seeing what’s possible","Transformation, power held with integrity","The order that lets energy flow",
 "Permission to be who you are","Passage between worlds"])}
lc = lambda t: t[0].lower() + t[1:]
DESC = {
 "mirror": "The Mirror shows people who they are: in a Mirror’s company, people see themselves more clearly than they can alone. Its colour is #6F93AE, and its note is F♯ at 373.36 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
 "alchemist": "Others feel something change around an Alchemist: a room settles, a person steadies. Its colour is #7E6A9A, and its note is G♯ at 419.08 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
 "visionary": "The Visionary sees whole horizons at once: what a person, a project or a world could become. Its colour is #5B6591, and its note is G at 395.56 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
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

# 1 Mon 30 pm: ritual, breathe with one note (the week's Reel, as a how-to)
PINS.append(when(dict(key="pin_ritual_one_breath", board="Morning Rituals", link=f"{SITE}/note/keystone",
 html=pin_page(f"""<div class="eye">Morning ritual · one minute</div>
<div class="t" style="font-size:96px;margin-top:34px">Breathe with<br><span class="it" style="font-size:84px">one steady note</span></div>
<div style="margin-top:30px">{ring(220, lit=['keystone'], stroke='#fff', quiet='rgba(255,255,255,.3)')}</div>
<div class="b" style="font-size:32px;opacity:.75">This week: C♯ · 279.70 Hz</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln2}">
{stepdiv(1,"Let the note sound","Before your phone, before the news.",ln2)}
{stepdiv(2,"Inhale for four","Feel the sound fill the room around you.",ln2)}
{stepdiv(3,"Exhale for six","Two rounds, then begin the day.",ln2)}</div>""", BLACK, "#fff", "thesoulchords.com"),
 title="A one-minute morning ritual with sound: breathe with one steady note before the day begins",
 desc="An easy morning ritual: before your phone, let one steady note sound, C♯ at 279.70 Hz this week. Inhale for four counts as the sound fills the room, exhale for six. Two rounds, then begin. The Pythagoreans began each day with a gentle melody; this is a way to begin yours."), "2026-11-30T20:10"))

# 2 Tue 1 am: palette, the Mirror
palette_pin("mirror", "In a Mirror’s company, people see themselves more clearly than they can alone.", "2026-12-01T09:10")

# 3 Tue 1 pm: reference chart, the twelve at a glance (threads)
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:11px 0;border-bottom:1px solid rgba(0,0,0,.1);text-align:left">
<span style="width:26px;height:26px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:62px;flex:none">{n[2]}</span>
<span style="font-family:Corm;font-size:40px;width:210px;flex:none">{n[1]}</span>
<span class="it" style="font-size:27px;opacity:.82;white-space:nowrap">{lc(THREAD[n[0]])}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_chart_threads", board="The 12 Soul Archetypes", link=f"{SITE}/archetypes",
 html=pin_page(f"""<div class="eye">A reference chart</div>
<div class="t" style="font-size:84px;margin-top:22px">The 12 soul archetypes<br><span class="it" style="font-size:64px">at a glance</span></div>
<div style="width:100%;margin-top:34px;border-top:1px solid rgba(0,0,0,.1)">{rows}</div>
<div class="b" style="font-size:30px;margin-top:26px;opacity:.7">Twelve notes, C to B. Every soul carries all twelve.</div>""", IVORY, INK, "thesoulchords.com"),
 title="The 12 soul archetypes at a glance: a reference chart of the twelve soul notes from C to B",
 desc="All twelve soul archetypes on one chart: the Wildling (C), the Keystone (C♯), the Beacon (D), the Manifestor (D♯), the Wayshower (E), the Noble (F), the Mirror (F♯), the Visionary (G), the Alchemist (G♯), the Architect (A), the Activator (A♯) and the Portal (B), each with its colour and its gift in a few words. Every soul carries all twelve; find the three that are yours."), "2026-12-01T20:10"))

# 4 Wed 2 am: quote, Iamblichus on Pythagoras hearing the music of the spheres
quote_pin("pin_quote_spheres", "He fixed his mind on the great symphony of the world, and heard the harmony of the spheres.",
 "Iamblichus, on Pythagoras · c. 300",
 "“He heard the harmony of the spheres.” Iamblichus on Pythagoras and the music of the spheres",
 "Around 300, Iamblichus wrote that Pythagoras, extending his hearing beyond the senses, fixed his mind on the great symphony of the world and alone heard the harmony of the spheres and the stars moving through them. Ancient wisdom on sound, the soul and the music of the spheres.",
 "2026-12-02T09:10", 74)

# 5 Wed 2 pm: Mathematics, the circle of fifths drawn on the ring
c5 = [(i*7) % 12 for i in range(12)]
cc, rr = 380, 300
P = [(cc+rr*math.cos(math.radians(-90+i*30)), cc+rr*math.sin(math.radians(-90+i*30))) for i in range(12)]
star = " ".join(f"{P[i][0]:.1f},{P[i][1]:.1f}" for i in c5)
dots = "".join(f'<circle cx="{P[i][0]:.1f}" cy="{P[i][1]:.1f}" r="30" fill="{N[i][4]}"/><text x="{cc+(rr+70)*math.cos(math.radians(-90+i*30)):.1f}" y="{cc+(rr+70)*math.sin(math.radians(-90+i*30))+13:.1f}" text-anchor="middle" font-family="Corm" font-size="38" fill="{INK}">{N[i][2]}</text>' for i in range(12))
svg = f'<svg width="760" height="760" viewBox="-20 -20 800 800"><circle cx="{cc}" cy="{cc}" r="{rr}" fill="none" stroke="#bbb" stroke-width="1.5"/><polygon points="{star}" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round" opacity=".75"/>{dots}</svg>'
PINS.append(when(dict(key="pin_circle_fifths", board="Music of the Spheres", link=SITE,
 html=pin_page(f"""<div class="eye">The mathematics of harmony</div>
<div class="t" style="font-size:92px;margin-top:30px">Twelve fifths<br><span class="it" style="font-size:76px">make one circle</span></div>
<div style="margin-top:24px">{svg}</div>
<div class="b" style="font-size:36px;margin-top:10px;max-width:800px">Step up a fifth, 3:2, twelve times: C, G, D, A, E, B, F♯, C♯, G♯, D♯, A♯, F, and home to C. The line visits every note once.</div>""", IVORY, INK, "thesoulchords.com"),
 title="The circle of fifths drawn on the circle of 12 notes: Pythagoras’s 3:2 visits every note once",
 desc="Start on C and step up a perfect fifth, the Pythagorean ratio 3:2, twelve times: C, G, D, A, E, B, F♯, C♯, G♯, D♯, A♯, F, and home. Drawn on the circle of twelve notes, the path becomes a twelve-pointed star that touches every note exactly once. The mathematics of music and the music of the spheres."), "2026-12-02T20:10"))

# 6 Thu 3 am: which one are you? as teachers
short = {"wildling":"holds class under the trees","keystone":"makes the classroom feel like home","beacon":"turns a test into a celebration",
 "manifestor":"finds the mentor you needed","wayshower":"started the school garden","noble":"hears the quiet one at the back",
 "mirror":"shows you what you understood","visionary":"sees the scientist in you","alchemist":"settles a restless room",
 "architect":"makes the hard thing clear","activator":"says the line you keep for life","portal":"brings the question that opens minds"}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.12);text-align:left">
<span style="width:22px;height:22px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:230px">{n[1]}</span>
<span class="it" style="font-size:31px;opacity:.82">{short[n[0]]}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_which_teachers", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Which one are you?</div>
<div class="t" style="font-size:84px;margin-top:28px">The 12 soul archetypes<br><span class="it" style="font-size:72px">as teachers</span></div>
<div style="width:100%;margin-top:40px;border-top:1px solid rgba(255,255,255,.12)">{rows}</div>""", BLACK, "#fff", "Find your chord · thesoulchords.com"),
 title="Which soul archetype are you as a teacher? The 12 soul notes in the classroom",
 desc="One holds class under the trees, one makes the hard thing clear, one says the line you keep for life. Twelve soul archetypes, twelve notes of the octave, twelve ways love moves in a classroom. Which one taught you, and which one are you? Find your soul chord, free."), "2026-12-03T09:10"))

# 7 Thu 3 pm: ritual, listen for three sounds
PINS.append(when(dict(key="pin_ritual_three_sounds", board="Sound and the Soul", link=SITE,
 html=pin_page(f"""<div class="eye">Sound meditation · one minute</div>
<div class="t" style="font-size:96px;margin-top:34px">Listen for<br><span class="it" style="font-size:84px">three sounds</span></div>
<div style="margin-top:30px">{ring(200, lit=['wildling','mirror','portal'], stroke=INK, quiet='#CFCFCF')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln}">
{stepdiv(1,"The farthest sound","Traffic, wind, a bird. Let it come to you.",ln)}
{stepdiv(2,"The nearest sound","The hum of the room, the clock, the fridge.",ln)}
{stepdiv(3,"The sound inside","Your own breath. Stay with it for three breaths.",ln)}</div>""", IVORY, INK, "thesoulchords.com"),
 title="Listen for three sounds: a one-minute sound meditation for a calmer mind",
 desc="A one-minute sound meditation you can do anywhere: close your eyes and find the farthest sound you can hear, then the nearest, then the sound of your own breath. Stay with the breath for three rounds. Listening is the oldest way of coming home to yourself."), "2026-12-03T20:10"))

# 8 Fri 4 am: palette, the Alchemist
palette_pin("alchemist", "Others feel something change around an Alchemist: a room settles, a person steadies.", "2026-12-04T09:10")

# 9 Fri 4 pm: quote, Iamblichus on songs at evening and morning
quote_pin("pin_quote_evening", "In the evening he freed them from the day’s tumult with music; at dawn, from the heaviness of night, with songs and the lyre.",
 "Iamblichus, on the Pythagoreans · c. 300",
 "“In the evening, music; at dawn, the lyre.” How the Pythagoreans began and ended the day with sound",
 "Iamblichus wrote that Pythagoras used melodies at evening to free his students from the day’s tumult and give them quiet sleep, and at dawn, songs and the lyre to lift the heaviness of the night. An ancient sound ritual for morning and evening, and spiritual wisdom on music and the soul.",
 "2026-12-04T20:10", 62)

# 10 Sat 5 am: Chord Geometry, the Cluster re-made tall
PINS.append(when(dict(key="pin_geometry_cluster", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Chord geometry · the thirteen</div>
<div class="t" style="font-size:112px;margin-top:30px">The Cluster</div>
<div class="it" style="font-size:52px;margin-top:12px">three neighbours on the circle</div>
<div style="margin-top:30px">{ring(560, lit=CL, tri=CL, sw=1.6, quiet='#CFCFCF')}</div>
<div class="b" style="font-size:40px;margin-top:20px;max-width:800px">Three notes, each a semitone from the next: the smallest triangle on the ring, and a warm, rubbing shimmer that never quite settles.</div>""", IVORY, INK, "Find your chord · thesoulchords.com"),
 title="The Cluster chord geometry: three neighbouring notes on the circle of twelve, C, C♯ and D",
 desc="One of the 13 chord geometries: the Cluster, three notes side by side on the circle of twelve, each a semitone apart, like C, C♯ and D at 264, 279.70 and 296.33 Hz. The smallest triangle on the ring and the closest harmony. What geometry is your soul chord?"), "2026-12-05T09:10"))

# 11 Sat 5 pm: palette, the Visionary
palette_pin("visionary", "Visionaries see whole horizons at once: what a person, a project or a world could become.", "2026-12-05T20:10")

# 12 Sun 6 am: Mathematics, the octave is 2:1
def wave(cycles, col, w=760, h=120):
    pts = " ".join(f"{x:.1f},{h/2 - (h/2-8)*math.sin(2*math.pi*cycles*x/w):.1f}" for x in range(0, w+1, 4))
    return f'<svg width="{w}" height="{h}"><polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3"/></svg>'
PINS.append(when(dict(key="pin_octave", board="Music of the Spheres", link=SITE,
 html=pin_page(f"""<div class="eye">The mathematics of harmony</div>
<div class="t" style="font-size:96px;margin-top:30px">Why 264 and 528<br><span class="it" style="font-size:80px">sound like one note</span></div>
<div style="margin-top:60px">{wave(3,'#74854A')}</div><div class="b" style="font-size:36px;margin:6px 0 30px">C · 264 Hz</div>
<div>{wave(6,INK)}</div><div class="b" style="font-size:36px;margin-top:6px">C, an octave up · 528 Hz</div>
<div class="t" style="font-size:150px;margin-top:40px">2:1</div>
<div class="b" style="font-size:38px;max-width:780px">Double the vibration and the note returns, higher. Every second wave lines up exactly, so the ear hears them as the same note.</div>""", IVORY, INK, "thesoulchords.com"),
 title="The octave explained: why 264 Hz and 528 Hz sound like the same note (the ratio 2:1)",
 desc="Double a frequency and you get the same note an octave higher: C at 264 Hz and C at 528 Hz. Every second wave of the higher note lines up with the lower, so the ear hears them as one. Pythagoras found it on a single string: halve the length, and the note returns an octave up. The simplest harmony in the music of the spheres."), "2026-12-06T09:10"))

# 13 Sun 6 pm: evening ritual, an open fifth to let the day go
Ks, Gs = N[IDX["keystone"]], N[IDX["alchemist"]]
PINS.append(when(dict(key="pin_ritual_evening", board="Sound and the Soul", link=SITE,
 html=pin_page(f"""<div class="eye">Evening ritual · two minutes</div>
<div class="t" style="font-size:96px;margin-top:34px">Let the day go</div>
<div class="it" style="font-size:50px;margin-top:12px">an open fifth before sleep</div>
<div style="margin-top:30px">{ring(220, lit=['keystone','alchemist'], stroke='#fff', quiet='rgba(255,255,255,.3)')}</div>
<div class="b" style="font-size:32px;opacity:.75">C♯ + G♯ · 279.70 + 419.08 Hz</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln2}">
{stepdiv(1,"Dim the lights","Let two notes sound together, softly.",ln2)}
{stepdiv(2,"Breathe out longer","Than you breathe in. The day loosens.",ln2)}
{stepdiv(3,"Let it fade","Stay for the silence after the sound.",ln2)}</div>""", BLACK, "#fff", "thesoulchords.com"),
 title="Let the day go: a two-minute evening sound ritual with an open fifth before sleep",
 desc="The Pythagoreans used music at evening to free the mind from the day’s tumult. A simple version: dim the lights, let two notes sound together softly (an open fifth, C♯ and G♯ at 279.70 and 419.08 Hz), breathe out longer than you breathe in, and stay for the silence after the sound fades. A gentle evening ritual with sound."), "2026-12-06T20:10"))

# ================================================================ RENDER
manifest = {"feed": [], "pins": []}
tmp = pathlib.Path(tempfile.mkdtemp())
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for post in posts:
        files = []
        for j, html in enumerate(post["slides"], 1):
            f = tmp / f"{post['key']}_{j:02d}.html"; f.write_text(html)
            pg.goto(f.as_uri()); pg.wait_for_timeout(250)
            name = f"{post['key']}_{j:02d}.jpg"
            pg.screenshot(path=str(OUT / name), type="jpeg", quality=92); files.append(name)
        manifest["feed"].append({k: v for k, v in post.items() if k != "slides"} | {"files": files})
    pg = b.new_page(viewport={"width": 1000, "height": 1500})
    for pin in PINS:
        f = tmp / f"{pin['key']}.html"; f.write_text(pin["html"])
        pg.goto(f.as_uri()); pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f"{pin['key']}.jpg"), type="jpeg", quality=92)
        manifest["pins"].append({k: v for k, v in pin.items() if k != "html"} | {"file": f"{pin['key']}.jpg"})
    b.close()
manifest["reel"] = {"file": "media/attunements/morning_attunement_Csharp_keystone.mp4",
 "ig": """At dawn, the Pythagoreans played a gentle melody before any task, so the soul could leave sleep and meet the day well-tuned.

This week’s note is the Keystone, C♯ at 279.70 Hz: a steady centre, the sound of home. Breathe with it for one minute before the day begins. What feels like home to you this morning?

Find your chord · link in bio""",
 "fb": """At dawn, the Pythagoreans played a gentle melody before any task, so the soul could leave sleep and meet the day well-tuned.

This week’s note is the Keystone, C♯ at 279.70 Hz: a steady centre, the sound of home. Breathe with it for one minute before the day begins. What feels like home to you this morning?

Find your chord · thesoulchords.com/note/keystone"""}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
print(sum(len(m["files"]) for m in manifest["feed"]), "slides,", len(PINS), "pins")
