"""Week of Monday 23 November 2026: feed slides and Pinterest pins.

Run from anywhere: python3 weeks/2026-11-23/build.py
Writes JPEG (q92) into media/2026-11-23/ and a manifest.json beside them.
The Monday Reel is made by weeks/2026-11-23/reel.py (the open fifth, C + G).
Quote sources: Boethius, Fundamentals of Music I.10, https://sourcelibrary.org/q/Bh8whBRdKDTzq5GqCIC
  Plato, Timaeus 47d (Jowett, 1871), https://sourcelibrary.org/q/BeqYUOswGqYzFfFK4Fo
"""
import math, pathlib, json, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
F = (REPO / "engine/node_modules/@fontsource").resolve()
OUT = REPO / "media/2026-11-23"; OUT.mkdir(parents=True, exist_ok=True)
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

# ---- Tue 24: The Notes, the Beacon (text from engine/note_page.html)
s, name, note, hz, col, fg = N[IDX["beacon"]]
quiet = 'rgba(17,17,17,.28)' if fg == '#111' else 'rgba(255,255,255,.35)'
posts.append(dict(key="beacon", series="The Notes", title="The Notes: the Beacon", slides=[
 page(f"""<div class="fr"><div class="eye">One of the twelve · {note} · {hz} Hz</div>
<div style="margin:56px 0 50px">{ring(420, lit=[s], stroke=fg, quiet=quiet, mono=fg)}</div>
<div class="h1" style="font-size:120px">The {name}</div>
<div class="it" style="font-size:48px;margin-top:22px;max-width:760px">Radiance and joy</div></div>""", col, fg),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">In a life</div><div class="body">Beacons light a room without trying. Their warmth, expression and celebration lift everyone near them, at a kitchen table or on a stage.</div></div>""", col, fg, "2 / 4"),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">The growing edge</div><div class="body">Letting themselves be seen on dim days too, and finding the people who shine for them.</div></div>""", col, fg, "3 / 4"),
 page(f"""<div class="fr"><div class="h1" style="font-size:96px">Is the {name}<br>one of your three?</div>
<div class="it" style="font-size:62px;margin-top:30px">Listen to yours.</div>
<div class="eye" style="margin-top:70px">Find your chord · link in bio</div></div>""", col, fg)],
 ig="""The Beacon · D · 296.33 Hz

Radiance and joy. Beacons light a room without trying, at a kitchen table or on a stage. Their growing edge is letting themselves be seen on dim days too.

Is the Beacon one of your three? Find your chord · link in bio""",
 fb="""The Beacon · D · 296.33 Hz

Radiance and joy. Beacons light a room without trying, at a kitchen table or on a stage. Their growing edge is letting themselves be seen on dim days too.

Is the Beacon one of your three? Find your chord · thesoulchords.com/note/beacon"""))

# ---- Thu 26: The Twelve on a hard day
hard = {
 "wildling":"Takes you outside. Ten minutes under the trees, and the day feels a little smaller.",
 "keystone":"Doesn’t ask what’s wrong. Just shows up with soup, and stays.",
 "beacon":"Finds the one thing still worth laughing about, and laughs with you, never at it.",
 "manifestor":"Quietly sends one message to the person who can help. By evening, you’re connected.",
 "wayshower":"Says the hard thing out loud first, so you don’t have to carry it alone.",
 "noble":"Makes sure you’ve eaten, and that no one is being unfair to you.",
 "mirror":"Listens all the way through, then tells you what you said. It sounds truer from them.",
 "visionary":"Reminds you this is one day, not the whole story. They can already see past it.",
 "alchemist":"Sits beside you, and the heaviness in the room shifts. You breathe easier without knowing why.",
 "architect":"Breaks the mess into three small steps, and does the first one with you.",
 "activator":"Says, “You’re allowed to feel this.” You’ll remember it for years.",
 "portal":"Sends you a song you didn’t know you needed. Something opens.",
}
slides = [page(f"""<div class="fr"><div>{ring(330, all_on=True)}</div><div class="eye" style="margin-top:58px">A series</div>
<div class="h1" style="font-size:112px;margin-top:22px">The twelve<br><span class="it" style="font-size:92px">on a hard day</span></div>
<div class="sm" style="margin-top:40px;color:#555">Same grey sky. Twelve ways love moves.</div>
<div class="eye" style="margin-top:60px;font-size:20px">Swipe →</div></div>""")]
for k, n in enumerate(N):
    slides.append(page(f"""<div class="fr"><div class="eye">{n[2]} · {n[3]} Hz</div>
<div style="margin-top:40px">{ring(240, lit=[n[0]])}</div>
<div class="h1" style="font-size:96px;margin-top:40px">The {n[1]}</div>
<div style="width:70px;height:2.5px;background:{n[4]};margin:38px auto 42px"></div>
<div class="body" style="font-size:52px">{hard[n[0]]}</div></div>""", n=f"{k+2:02d} / 14"))
slides.append(CTA())
posts.append(dict(key="hardday", series="The Twelve as…", title="The Twelve on a hard day", slides=slides,
 ig="""The twelve on a hard day. Same grey sky, twelve ways love moves.

Who shows up for you like this? Which one are you for the people you love?

Find your chord · link in bio""",
 fb="""The twelve on a hard day. Same grey sky, twelve ways love moves.

Who shows up for you like this? Which one are you for the people you love?

Find your chord · thesoulchords.com"""))

# ---- Sat 28: Harmonize, the Keystone + the Portal
IV = "#F6F2EC"
K, P = N[IDX["keystone"]], N[IDX["portal"]]
pair_ring = ring(300, lit=["keystone", "portal"])
posts.append(dict(key="harmonize_kp", series="Harmonize", title="Harmonize: the Keystone + the Portal", slides=[
 page(f"""<div class="fr"><div class="eye">Harmonize</div>
<div style="position:relative;width:640px;height:400px;margin:56px 0 30px">
<div style="position:absolute;left:40px;top:0;width:400px;height:400px;border-radius:50%;background:{K[4]};mix-blend-mode:multiply"></div>
<div style="position:absolute;right:40px;top:0;width:400px;height:400px;border-radius:50%;background:{P[4]};mix-blend-mode:multiply"></div></div>
<div class="h1" style="font-size:104px">The Keystone</div>
<div class="it" style="font-size:64px;margin:6px 0">and</div>
<div class="h1" style="font-size:104px">the Portal</div>
<div class="eye" style="margin-top:44px">C♯ · 279.70 Hz &nbsp;+&nbsp; B · 498.37 Hz</div></div>""", IV),
 page(f"""<div class="fr"><div class="eye">C♯ · 279.70 Hz</div>
<div class="h1" style="font-size:112px;margin-top:40px">The Keystone</div>
<div class="it" style="font-size:48px;margin-top:18px">Home and belonging</div>
<div class="body" style="margin-top:60px">Holds the people in their life together, the way a keystone holds the arch of a doorway home.</div></div>""", K[4], K[5], "2 / 5"),
 page(f"""<div class="fr"><div class="eye">B · 498.37 Hz</div>
<div class="h1" style="font-size:112px;margin-top:40px">The Portal</div>
<div class="it" style="font-size:48px;margin-top:18px">Passage between worlds</div>
<div class="body" style="margin-top:60px">The open channel through which the new enters the world. They perceive what others miss.</div></div>""", P[4], P[5], "3 / 5"),
 page(f"""<div class="fr"><div class="eye" style="margin-bottom:40px">How they meet</div>
<div>{pair_ring}</div>
<div class="body" style="font-size:52px;margin-top:40px">One holds the arch; the other opens the door. The Keystone’s steadiness gives the Portal ground, and through the Portal, new things arrive for the circle to gather around.</div></div>""", IV, n="4 / 5"),
 page(f"""<div class="fr"><div class="eye" style="margin-bottom:50px">In sound</div>
<div class="body" style="font-size:58px">On the ring they sit either side of C, a whole tone apart: close enough to rub, close enough to ring.</div>
<div class="it" style="font-size:58px;margin-top:70px">Which two notes meet in your life?</div>
<div class="eye" style="margin-top:56px">Find your chord · link in bio</div></div>""", IV, n="5 / 5")],
 ig="""Harmonize: the Keystone + the Portal

One holds the arch; the other opens the door. On the ring they sit either side of C, a whole tone apart, close enough to rub and to ring.

Which two notes meet in your life? Find your chord · link in bio""",
 fb="""Harmonize: the Keystone + the Portal

One holds the arch; the other opens the door. On the ring they sit either side of C, a whole tone apart, close enough to rub and to ring.

Which two notes meet in your life? Find your chord · thesoulchords.com/note/keystone · thesoulchords.com/note/portal"""))

# ================================================================ PINS (two a day, Nov 23 pm to Nov 29 pm)
PINS = []
def when(pin, slot): pin["slot"] = slot; return pin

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
     title=f"The {k[1]} soul archetype colour palette: {THREAD[slug].lower()}, {k[2]} at {k[3]} Hz",
     desc=DESC[slug]), slot))
THREAD = {"beacon": "Radiance and joy", "portal": "Passage between worlds"}
DESC = {
 "beacon": "The Beacon lights a room without trying: warmth, expression and celebration that lift everyone near them. Its colour is #D4935A, and its note is D at 296.33 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
 "portal": "The Portal is the passage between worlds, the open channel through which the new enters. Its colour is #5E9EA3, and its note is B at 498.37 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
}

# 1 Mon 23 pm: palette, the Beacon
palette_pin("beacon", "Beacons light a room without trying. Their warmth lifts everyone near them.", "2026-11-23T20:10")

# 2 Tue 24 am: reference chart, the twelve frequencies
rows = "".join(f"""<div style="display:flex;align-items:center;gap:26px;padding:8px 0;border-bottom:1px solid rgba(0,0,0,.1);text-align:left">
<span style="width:30px;height:30px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:44px;width:80px">{n[2]}</span>
<span style="font-family:Fig;font-weight:300;font-size:32px;width:220px;font-variant-numeric:tabular-nums">{n[3]} Hz</span>
<span class="it" style="font-size:40px">the {n[1]}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_chart_hz", board="Sound and the Soul", link=f"{SITE}/archetypes",
 html=pin_page(f"""<div class="eye">A reference chart</div>
<div class="t" style="font-size:80px;margin-top:22px">The 12 soul notes<br><span class="it" style="font-size:62px">and their frequencies</span></div>
<div style="width:100%;margin-top:26px;border-top:1px solid rgba(0,0,0,.1)">{rows}</div>
<div class="b" style="font-size:30px;margin-top:24px;opacity:.7">One octave, C to B, tuned to A = 444 Hz</div>""", IVORY, INK, "thesoulchords.com"),
 title="The 12 soul notes and their frequencies in Hz: a sound healing reference chart from C to B",
 desc="Twelve notes of the octave, twelve soul archetypes: C, the Wildling, at 264 Hz, up to B, the Portal, at 498.37 Hz, tuned to A = 444 Hz. A simple frequency chart for sound meditation and for finding the three notes of your soul chord."), "2026-11-24T09:10"))

# 3 Tue 24 pm: ritual, hum one note
ln2 = "rgba(255,255,255,.14)"
PINS.append(when(dict(key="pin_ritual_hum", board="Morning Rituals", link=SITE,
 html=pin_page(f"""<div class="eye">Morning ritual · two minutes</div>
<div class="t" style="font-size:100px;margin-top:34px">Hum one note</div>
<div class="it" style="font-size:48px;margin-top:14px">before the day begins</div>
<div style="margin-top:34px">{ring(220, all_on=True, stroke='#fff')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln2}">
{stepdiv(1,"Sit tall","Feet on the floor, eyes soft or closed.",ln2)}
{stepdiv(2,"Hum low","One easy note, for the whole length of a breath.",ln2)}
{stepdiv(3,"Feel where it rings","Chest, throat, face. Five breaths, then begin.",ln2)}</div>""", BLACK, "#fff", "thesoulchords.com"),
 title="Hum one note: a two-minute sound meditation for a calm morning ritual",
 desc="The simplest morning ritual with sound: sit tall, hum one easy low note for a whole breath, and feel where it rings in your chest, throat and face. Five breaths, then begin the day. The Pythagoreans began each morning with gentle music; this is a way to begin yours."), "2026-11-24T20:10"))

# 4 Wed 25 am: quote, Boethius on Pythagoras at the forge (Fundamentals of Music I.10)
def quote_pin(key, q, who, title, desc, slot, size=72):
    PINS.append(when(dict(key=key, board="Ancient Wisdom Quotes", link=SITE, title=title, desc=desc,
     html=pin_page(f"""<div style="flex:1"></div><div class="it" style="font-size:150px;line-height:.5;opacity:.5">“</div>
<div class="it" style="font-size:{size}px;line-height:1.22;margin-top:30px">{q}</div>
<div style="width:80px;height:2px;background:#fff;opacity:.6;margin:56px auto 40px"></div>
<div class="eye">{who}</div><div style="flex:1"></div>""", BLACK, "#fff", "thesoulchords.com")), slot))
quote_pin("pin_quote_forge", "Passing a blacksmith’s workshop, he heard the hammers ring out, from many sounds, one harmony.",
 "Boethius, on Pythagoras · c. 520",
 "“He heard the hammers ring out one harmony.” Boethius on how Pythagoras discovered music’s ratios",
 "Around 520 Boethius told how Pythagoras, passing a blacksmith’s workshop, heard the hammers ring out one harmony from many sounds, then weighed them and found the octave, the fifth and the fourth in simple numbers. Ancient wisdom on sound and the music of the spheres.",
 "2026-11-25T09:10", 70)

# 5 Wed 25 pm: the monochord (Mathematics re-made tall)
def string_row(frac, ratio, nm):
    w = 760
    return f"""<div style="width:{w}px;margin:22px auto 0;text-align:left">
<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="it" style="font-size:46px">{nm}</span><span style="font-family:Corm;font-size:52px">{ratio}</span></div>
<div style="position:relative;height:34px;margin-top:8px">
<div style="position:absolute;left:0;right:0;top:16px;height:2px;background:#ccc"></div>
<div style="position:absolute;left:0;width:{w*frac:.0f}px;top:14px;height:6px;border-radius:3px;background:{INK}"></div>
<div style="position:absolute;left:{w*frac-2:.0f}px;top:0;width:4px;height:34px;background:#A9483A"></div></div></div>"""
PINS.append(when(dict(key="pin_monochord", board="Music of the Spheres", link=SITE,
 html=pin_page(f"""<div class="eye">The mathematics of harmony</div>
<div class="t" style="font-size:96px;margin-top:30px">One string,<br><span class="it" style="font-size:80px">three harmonies</span></div>
<div class="b" style="font-size:36px;margin-top:30px;opacity:.8">Pythagoras’s monochord: stop the string, and the note follows number.</div>
<div style="margin-top:30px">{string_row(1,'1:1','the whole string')}{string_row(1/2,'2:1','half · the octave')}{string_row(2/3,'3:2','two thirds · the fifth')}{string_row(3/4,'4:3','three quarters · the fourth')}</div>""", IVORY, INK, "thesoulchords.com"),
 title="The monochord: how Pythagoras found the octave, fifth and fourth in one string (2:1, 3:2, 4:3)",
 desc="Pythagoras measured harmony with a single string. Half its length sounds the octave (2:1), two thirds the fifth (3:2), three quarters the fourth (4:3). The simplest ratios make the sweetest harmonies: the mathematics of music and the music of the spheres."), "2026-11-25T20:10"))

# 6 Thu 26 am: which one are you? on a hard day
short = {"wildling":"takes you outside","keystone":"shows up with soup, and stays","beacon":"finds the thing still worth laughing about",
 "manifestor":"connects you with the one who can help","wayshower":"says the hard thing first","noble":"makes sure you’ve eaten",
 "mirror":"tells you what you said","visionary":"sees past this one day","alchemist":"quietly shifts the heaviness",
 "architect":"breaks it into three small steps","activator":"says you’re allowed to feel this","portal":"sends the song you needed"}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.12);text-align:left">
<span style="width:22px;height:22px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:230px">{n[1]}</span>
<span class="it" style="font-size:31px;opacity:.82">{short[n[0]]}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_which_hard_day", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Which one are you?</div>
<div class="t" style="font-size:84px;margin-top:28px">The 12 soul archetypes<br><span class="it" style="font-size:72px">on a hard day</span></div>
<div style="width:100%;margin-top:40px;border-top:1px solid rgba(255,255,255,.12)">{rows}</div>""", BLACK, "#fff", "Find your chord · thesoulchords.com"),
 title="Which soul archetype are you on a hard day? How the 12 soul notes show up for the people they love",
 desc="One shows up with soup and stays, one breaks the mess into three small steps, one sends the song you needed. Twelve soul archetypes, twelve notes of the octave, twelve ways love moves on a hard day. Which one are you? Find your soul chord, free."), "2026-11-26T09:10"))

# 7 Thu 26 pm: ritual, a sound reset for a hard day
ln = "rgba(0,0,0,.12)"
PINS.append(when(dict(key="pin_ritual_reset", board="Sound and the Soul", link=SITE,
 html=pin_page(f"""<div class="eye">Sound meditation · one minute</div>
<div class="t" style="font-size:92px;margin-top:34px">A sound reset<br><span class="it" style="font-size:76px">for a hard day</span></div>
<div style="margin-top:30px">{ring(200, lit=['wildling','visionary'], stroke=INK, quiet='#CFCFCF')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln}">
{stepdiv(1,"Hand on your chest","Feel the breath move under it.",ln)}
{stepdiv(2,"Hum low and long","Let the sound last as long as the breath.",ln)}
{stepdiv(3,"Then one quiet breath","Listen to the silence after. Three times.",ln)}</div>""", IVORY, INK, "thesoulchords.com"),
 title="A one-minute sound meditation for a hard day: hum, breathe, and listen to the silence",
 desc="When the day is heavy: put a hand on your chest, hum one low note for as long as the breath lasts, then take one quiet breath and listen to the silence after. Three rounds, one minute. A gentle sound ritual for the soul."), "2026-11-26T20:10"))

# 8 Fri 27 am: palette, the Portal
palette_pin("portal", "The open channel through which the new enters the world.", "2026-11-27T09:10")

# 9 Fri 27 pm: quote, Plato, Timaeus 47d (Jowett 1871, public domain)
quote_pin("pin_quote_plato", "Harmony was given to us by the Muses, to bring the soul back into tune with itself.",
 "Plato · Timaeus · c. 360 BC",
 "“Harmony was given to us to bring the soul back into tune with itself.” Plato on music and the soul",
 "In the Timaeus, Plato wrote that harmony moves like the soul itself, and that the Muses gave it to us not for idle pleasure but to bring an untuned soul back into harmony and agreement with itself. Ancient wisdom on sound, music and the soul.",
 "2026-11-27T20:10", 74)

# 10 Sat 28 am: Harmonize, the Keystone + the Portal re-made tall
PINS.append(when(dict(key="pin_harmonize_kp", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Harmonize · two soul notes</div>
<div style="position:relative;width:640px;height:400px;margin:56px 0 40px">
<div style="position:absolute;left:40px;top:0;width:400px;height:400px;border-radius:50%;background:{K[4]};mix-blend-mode:multiply"></div>
<div style="position:absolute;right:40px;top:0;width:400px;height:400px;border-radius:50%;background:{P[4]};mix-blend-mode:multiply"></div></div>
<div class="t" style="font-size:96px">The Keystone</div><div class="it" style="font-size:58px;margin:4px 0">and</div><div class="t" style="font-size:96px">the Portal</div>
<div class="b" style="font-size:38px;margin-top:40px;max-width:780px">One holds the arch; the other opens the door. Either side of C, a whole tone apart: close enough to rub, close enough to ring.</div>""", IVORY, INK, "Find your chord · thesoulchords.com"),
 title="The Keystone and the Portal: how two soul archetypes harmonize, C♯ and B",
 desc="The Keystone (C♯, 279.70 Hz) holds the people in their life together; the Portal (B, 498.37 Hz) is how the new enters the world. One holds the arch, the other opens the door. Two of the twelve soul archetypes, and how their notes meet."), "2026-11-28T09:10"))

# 11 Sat 28 pm: the colour wheel of sound
c, r = 430, 330
dots = "".join(f"""<circle cx="{c+r*math.cos(math.radians(-90+i*30)):.1f}" cy="{c+r*math.sin(math.radians(-90+i*30)):.1f}" r="52" fill="{n[4]}"/>
<text x="{c+(r+96)*math.cos(math.radians(-90+i*30)):.1f}" y="{c+(r+96)*math.sin(math.radians(-90+i*30))+14:.1f}" text-anchor="middle" font-family="Corm" font-size="42" fill="#fff">{n[2]}</text>""" for i, n in enumerate(N))
wheel = f'<svg width="860" height="860" viewBox="-40 -40 940 940"><circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="rgba(255,255,255,.5)" stroke-width="2"/>{dots}</svg>'
PINS.append(when(dict(key="pin_wheel", board="Sound and the Soul", link=f"{SITE}/archetypes",
 html=pin_page(f"""<div class="eye">Twelve notes · twelve colours</div>
<div class="t" style="font-size:96px;margin-top:30px">The colour wheel<br><span class="it" style="font-size:80px">of sound</span></div>
<div style="margin-top:30px">{wheel}</div>
<div class="b" style="font-size:34px;margin-top:6px;opacity:.8">One octave around a circle, C at the top, 264 to 498.37 Hz</div>""", BLACK, "#fff", "thesoulchords.com"),
 title="The colour wheel of sound: the 12 notes of the octave as 12 soul colours",
 desc="Place the twelve notes of the octave around a circle, C at the top, and give each its colour: olive for C, terracotta for C♯, amber for D, all the way to sea teal for B. A colour wheel of sound for the twelve soul archetypes."), "2026-11-28T20:10"))

# 12 Sun 29 am: your soul chord, three notes of twelve
tri = ["beacon", "mirror", "portal"]
PINS.append(when(dict(key="pin_three_notes", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">What is a soul chord?</div>
<div class="t" style="font-size:100px;margin-top:30px">Three notes<br><span class="it" style="font-size:82px">out of twelve</span></div>
<div style="margin-top:30px">{ring(460, lit=tri, tri=tri, sw=1.6, quiet='#CFCFCF')}</div>
<div class="b" style="font-size:42px;margin-top:20px;max-width:780px">Every soul carries all twelve. Three sound most clearly through you, and together they are your chord.</div>""", IVORY, INK, "Find your chord · thesoulchords.com"),
 title="What is your soul chord? The three notes of twelve that sound most clearly through you",
 desc="Every soul carries all twelve notes of the octave, and three sound most clearly through you. Together they make your soul chord, with its own harmony and its own geometry on the circle. Find the three notes of your soul chord, free."), "2026-11-29T09:10"))

# 13 Sun 29 pm: palette, the open fifth C + G
Cn, Gn = N[IDX["wildling"]], N[IDX["visionary"]]
sw_ = lambda n: f"""<div style="display:flex;flex-direction:column;align-items:center"><div style="width:360px;height:360px;border-radius:50%;background:{n[4]};color:{n[5]};display:flex;flex-direction:column;align-items:center;justify-content:center">
<div style="font-family:Corm;font-size:90px;line-height:1">{n[2]}</div><div style="font-family:Fig;font-size:24px;letter-spacing:.18em;margin-top:10px">{n[4]}</div></div>
<div style="font-family:Corm;font-size:38px;margin-top:18px">{n[3]} Hz</div></div>"""
PINS.append(when(dict(key="pin_palette_fifth", board="Sound and the Soul", link=SITE,
 html=pin_page(f"""<div class="eye">A palette of sound</div>
<div class="t" style="font-size:104px;margin-top:30px">The open fifth</div>
<div class="it" style="font-size:52px;margin-top:14px">C and G, the sound of 3:2</div>
<div style="display:flex;gap:40px;margin-top:70px">{sw_(Cn)}{sw_(Gn)}</div>
<div class="b" style="font-size:40px;margin-top:60px;max-width:780px">The most open harmony after the octave: two notes that sound like one steady, spacious tone.</div>""", IVORY, INK, "thesoulchords.com"),
 title="The open fifth in colour: C and G, 264 and 395.56 Hz, the sound of the ratio 3:2",
 desc="The open fifth is the most open harmony after the octave, found by Pythagoras in the ratio 3:2. Here it is in colour: olive green for C at 264 Hz, deep indigo for G at 395.56 Hz. A palette of sound and colour for sound meditation."), "2026-11-29T20:10"))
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
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
print(sum(len(m["files"]) for m in manifest["feed"]), "slides,", len(PINS), "pins")
