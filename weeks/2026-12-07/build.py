"""Week of Monday 7 December 2026: feed slides and Pinterest pins.

Run from anywhere: python3 weeks/2026-12-07/build.py
Writes JPEG (q92) into media/2026-12-07/ and a manifest.json beside them.
The Monday Reel is the open fifth, already rendered by weeks/2026-11-23/reel.py.
Three pins made for Nov 23 and never posted are copied in: pin_palette_fifth, pin_chart_hz, pin_wheel.
Quote sources (our own renderings from the Latin):
  Cicero, Dream of Scipio (On the Republic VI.18), quoted in Macrobius II.1: https://sourcelibrary.org/q/Bh4JidBMyNOVLnhiKji
  Kepler, Harmony of the World V (1619), p. 341 of the scan: https://sourcelibrary.org/q/BftPwBHdlOkcSHlHuD7
"""
import math, pathlib, json, shutil, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
F = (REPO / "engine/node_modules/@fontsource").resolve()
OUT = REPO / "media/2026-12-07"; OUT.mkdir(parents=True, exist_ok=True)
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

# ---- Tue Dec 8: The Notes, the Wayshower (text from engine/note_page.html)
s, name, note, hz, col, fg = N[IDX["wayshower"]]
quiet = 'rgba(17,17,17,.28)' if fg == '#111' else 'rgba(255,255,255,.35)'
posts.append(dict(key="wayshower", series="The Notes", title="The Notes: the Wayshower", slides=[
 page(f"""<div class="fr"><div class="eye">One of the twelve · {note} · {hz} Hz</div>
<div style="margin:56px 0 50px">{ring(420, lit=[s], stroke=fg, quiet=quiet, mono=fg)}</div>
<div class="h1" style="font-size:120px">The {name}</div>
<div class="it" style="font-size:48px;margin-top:22px;max-width:760px">The courage to go first</div></div>""", col, fg),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">In a life</div><div class="body">Wayshowers walk ahead where there is no path yet, carried by an inner knowing they can’t switch off. They see where things are broken and start the new way.</div></div>""", col, fg, "2 / 4"),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">The growing edge</div><div class="body">Setting the torch down to rest, and letting cycles of going and pausing carry them.</div></div>""", col, fg, "3 / 4"),
 page(f"""<div class="fr"><div class="h1" style="font-size:96px">Is the {name}<br>one of your three?</div>
<div class="it" style="font-size:62px;margin-top:30px">Listen to yours.</div>
<div class="eye" style="margin-top:70px">Find your chord · link in bio</div></div>""", col, fg)],
 ig="""The Wayshower · E · 332.62 Hz

The courage to go first. Wayshowers walk ahead where there is no path yet, carried by an inner knowing they can’t switch off. Their growing edge is setting the torch down to rest.

Is the Wayshower one of your three? Find your chord · link in bio""",
 fb="""The Wayshower · E · 332.62 Hz

The courage to go first. Wayshowers walk ahead where there is no path yet, carried by an inner knowing they can’t switch off. Their growing edge is setting the torch down to rest.

Is the Wayshower one of your three? Find your chord · thesoulchords.com/note/wayshower"""))

# ---- Thu Dec 10: The Twelve in the group chat
chat = {
 "wildling":"Sends one photo of the moon. No caption. Everyone goes to the window.",
 "keystone":"Started the chat, remembers every birthday, and notices when someone’s gone quiet.",
 "beacon":"Replies to your small good news in all caps, with a voice note of actual cheering.",
 "manifestor":"“Wait, you two need to meet.” Adds someone new. By Friday it’s a plan.",
 "wayshower":"“I’m going. Saturday, 7 am.” Doesn’t check who’s coming. Half the chat turns up.",
 "noble":"“Does Sunday work for everyone?” Then waits until the last, quietest person has answered.",
 "mirror":"Reads your nine messages and sends back one line. It’s exactly what you meant.",
 "visionary":"“What if we all lived on one street?” It’s 11 pm. They’ve drawn the street.",
 "alchemist":"The chat gets tense. They send one message, and everyone breathes out.",
 "architect":"Forty messages about dinner. Then one: place, time, who’s bringing what. Pinned.",
 "activator":"Sends a message exactly as they’d say it out loud. Suddenly everyone else does too.",
 "portal":"Silent for a week. Then a song at midnight, and it’s the one you needed.",
}
slides = [page(f"""<div class="fr"><div>{ring(330, all_on=True)}</div><div class="eye" style="margin-top:58px">A series</div>
<div class="h1" style="font-size:112px;margin-top:22px">The twelve<br><span class="it" style="font-size:92px">in the group chat</span></div>
<div class="sm" style="margin-top:40px;color:#555">Same chat. Same plans. Twelve ways love moves.</div>
<div class="eye" style="margin-top:60px;font-size:20px">Swipe →</div></div>""")]
for k, n in enumerate(N):
    slides.append(page(f"""<div class="fr"><div class="eye">{n[2]} · {n[3]} Hz</div>
<div style="margin-top:40px">{ring(240, lit=[n[0]])}</div>
<div class="h1" style="font-size:96px;margin-top:40px">The {n[1]}</div>
<div style="width:70px;height:2.5px;background:{n[4]};margin:38px auto 42px"></div>
<div class="body" style="font-size:52px">{chat[n[0]]}</div></div>""", n=f"{k+2:02d} / 14"))
slides.append(CTA())
_c = """The twelve in the group chat. Same chat, same plans, twelve ways love moves.

Which one are you, and which one hasn’t replied since Tuesday?

Find your chord · """
posts.append(dict(key="groupchat", series="The Twelve as…", title="The Twelve in the group chat", slides=slides, ig=_c+"link in bio", fb=_c+"thesoulchords.com"))

# ---- Sat Dec 12: Mathematics of Harmony, 2:1, 3:2, 4:3
CC, FF, GG = N[IDX["wildling"]], N[IDX["noble"]], N[IDX["visionary"]]
def ratio_slide(r, nm, hi, lo, chi, hiname, loname, text, n):
    return page(f"""<div class="fr" style="padding-top:110px"><div class="h1" style="font-size:170px">{r}</div>
<div class="it" style="font-size:60px;margin-top:4px">{nm}</div>
<div style="margin-top:64px">{pair(lo, hi, CC[4], chi)}</div>
<div class="eye" style="margin-top:46px">{hiname} &nbsp;over&nbsp; {loname}</div>
<div class="body" style="font-size:48px;margin-top:44px">{text}</div></div>""", n=n)
posts.append(dict(key="ratios", series="Mathematics of Harmony", title="Mathematics: 2:1, 3:2, 4:3", slides=[
 page("""<div class="fr"><div class="eye">The mathematics of harmony</div>
<div class="h1" style="font-size:190px;margin-top:50px;line-height:1.08">2:1<br>3:2<br>4:3</div>
<div class="it" style="font-size:56px;margin-top:44px">three ratios inside almost every song</div></div>"""),
 ratio_slide("2:1", "the octave", 2, 1, "#111", "C · 528 Hz", "C · 264 Hz", "Two waves for every one. They meet so often that the ear hears one note, higher.", "2 / 6"),
 ratio_slide("3:2", "the fifth", 3, 2, GG[4], "G · 395.56 Hz", "C · 264 Hz", "Three waves for every two. Open and steady, like a door left ajar.", "3 / 6"),
 ratio_slide("4:3", "the fourth", 4, 3, FF[4], "F · 352.40 Hz", "C · 264 Hz", "Four waves for every three. It leans a little, the way a question does.", "4 / 6"),
 page("""<div class="fr"><svg width="360" height="320" viewBox="0 0 360 320">"""
  + "".join(f'<circle cx="{180+(j-(r/2))*92:.0f}" cy="{40+r*80}" r="17" fill="#111"/>' for r in range(4) for j in range(r+1))
  + """</svg><div class="body" style="margin-top:60px">One, two, three, four. The first harmonies need no other numbers, and together the four make ten. The Pythagoreans called this figure the tetractys.</div>
<div class="sm" style="font-size:25px;margin-top:54px;color:#666">On our ring G and F sit a hair from the pure ratios (396 and 352 Hz),<br>so that all twelve notes can share one circle.</div></div>""", n="5 / 6"),
 CTA()],
 ig="""2:1 is the octave. 3:2 is the fifth. 4:3 is the fourth.

When two notes meet in small, simple numbers, their waves keep arriving together, and the ear hears rest. The Pythagoreans found all three in one, two, three and four.

Which one do you hear first in a song you love? Find your chord · link in bio""",
 fb="""2:1 is the octave. 3:2 is the fifth. 4:3 is the fourth.

When two notes meet in small, simple numbers, their waves keep arriving together, and the ear hears rest. The Pythagoreans found all three in one, two, three and four.

Which one do you hear first in a song you love? Find your chord · thesoulchords.com"""))

# ================================================================ PINS (two a day, Dec 7 pm to Dec 13 pm)
PINS = []
def when(pin, slot): pin["slot"] = slot; return pin
THREAD = {k[0]: t for k, t in zip(N, ["Kinship with the Earth","Home and belonging","Radiance and joy","Connection, the weaving of threads",
 "The courage to go first","Peace for all beings","Love reflected","Seeing what’s possible","Transformation, power held with integrity","The order that lets energy flow",
 "Permission to be who you are","Passage between worlds"])}
lc = lambda t: t[0].lower() + t[1:]
DESC = {
 "wayshower": "The Wayshower goes first, walking ahead where there is no path yet. Its colour is #A9483A, and its note is E at 332.62 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
 "architect": "The Architect builds the structures, systems and spaces that let everything else work, and brings calm order where there was chaos. Its colour is #6E7780, and its note is A at 444 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
 "noble": "The Noble carries an inner compass of fairness and a heart that reaches far beyond itself. Its colour is #6E9C87, and its note is F at 352.40 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord.",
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

OLD = {p["key"]: p for p in json.loads((REPO / "media/2026-11-23/manifest.json").read_text())["pins"]}
def reuse(key, slot, **kw):  # a pin made for Nov 23 and never posted
    shutil.copy(REPO / f"media/2026-11-23/{key}.jpg", OUT / f"{key}.jpg")
    PINS.append(OLD[key] | kw | {"slot": slot, "html": None})

# 1 Mon 7 pm: the open fifth in colour (the week's Reel)
reuse("pin_palette_fifth", "2026-12-07T20:10")

# 2 Tue 8 am: palette, the Wayshower
palette_pin("wayshower", "Wayshowers walk ahead where there is no path yet.", "2026-12-08T09:10")

# 3 Tue 8 pm: the frequency chart
reuse("pin_chart_hz", "2026-12-08T20:10", title="The 12 soul notes and their frequencies in Hz: a sound meditation reference chart from C to B")

# 4 Wed 9 am: quote, Cicero, the Dream of Scipio
quote_pin("pin_quote_cicero", "What is this sound, so great and so sweet, that fills my ears?", "Cicero · The Dream of Scipio · c. 51 BC",
 "“What is this sound, so great and so sweet?” Cicero on the music of the spheres",
 "In Cicero’s Dream of Scipio, Scipio stands among the stars and hears a sound so great and so sweet that he has to ask what it is. The answer: the music of the spheres, made by the turning heavens themselves. Ancient wisdom on sound and the soul, c. 51 BC.",
 "2026-12-09T09:10", 84)

# 5 Wed 9 pm: reference chart, every interval from C and its pure ratio
IV12 = [("C♯","minor second","16:15"),("D","major second","9:8"),("D♯","minor third","6:5"),("E","major third","5:4"),("F","perfect fourth","4:3"),
 ("F♯","tritone","45:32"),("G","perfect fifth","3:2"),("G♯","minor sixth","8:5"),("A","major sixth","5:3"),("A♯","minor seventh","9:5"),("B","major seventh","15:8"),("C","octave","2:1")]
colr = {n[2]: n[4] for n in N}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:26px;padding:9px 0;border-bottom:1px solid rgba(0,0,0,.1);text-align:left">
<span style="width:28px;height:28px;border-radius:50%;background:{colr[a]};flex:none"></span>
<span style="font-family:Corm;font-size:42px;width:150px;flex:none">C to {a}</span>
<span class="it" style="font-size:38px;flex:1">{b}</span>
<span style="font-family:Corm;font-size:44px">{c}</span></div>""" for a, b, c in IV12)
PINS.append(when(dict(key="pin_chart_intervals", board="Music of the Spheres", link=SITE,
 html=pin_page(f"""<div class="eye">A reference chart</div>
<div class="t" style="font-size:84px;margin-top:22px">The 12 intervals<br><span class="it" style="font-size:66px">and their ratios</span></div>
<div style="width:100%;margin-top:28px;border-top:1px solid rgba(0,0,0,.1)">{rows}</div>
<div class="b" style="font-size:30px;margin-top:24px;opacity:.75">The smaller the numbers, the more the sound rests.</div>""", IVORY, INK, "thesoulchords.com"),
 title="The 12 musical intervals and their ratios: a music theory chart from minor second to octave",
 desc="Every interval within one octave and its pure ratio: the fifth is 3:2, the fourth 4:3, the major third 5:4, all the way to the octave, 2:1. The smaller the numbers, the more the sound rests; the larger, the more it rubs. A simple reference chart for music theory and the mathematics of harmony."), "2026-12-09T20:10"))

# 6 Thu 10 am: which one are you? in the group chat
short = {"wildling":"one photo of the moon, no caption","keystone":"remembers every birthday","beacon":"cheers for you in all caps",
 "manifestor":"“wait, you two need to meet”","wayshower":"“I’m going. Saturday, 7 am.”","noble":"waits until everyone has answered",
 "mirror":"says what you meant, in one line","visionary":"“what if we all lived on one street?”","alchemist":"one message, and everyone breathes out",
 "architect":"place, time, who’s bringing what","activator":"types exactly how they talk","portal":"the right song, at midnight"}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.12);text-align:left">
<span style="width:22px;height:22px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:210px;flex:none">{n[1]}</span>
<span class="it" style="font-size:31px;opacity:.82;white-space:nowrap">{short[n[0]]}</span></div>""" for n in N)
PINS.append(when(dict(key="pin_which_groupchat", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Which one are you?</div>
<div class="t" style="font-size:84px;margin-top:28px">The 12 soul archetypes<br><span class="it" style="font-size:72px">in the group chat</span></div>
<div style="width:100%;margin-top:40px;border-top:1px solid rgba(255,255,255,.12)">{rows}</div>""", BLACK, "#fff", "Find your chord · thesoulchords.com"),
 title="Which soul archetype are you in the group chat? The 12 soul notes, one message each",
 desc="One sends a photo of the moon with no caption, one remembers every birthday, one pins the plan after forty messages about dinner. Twelve soul archetypes, twelve notes of the octave, twelve ways love moves in a group chat. Which one are you? Find your soul chord, free."), "2026-12-10T09:10"))

# 7 Thu 10 pm: sound meditation, follow one sound to its end
PINS.append(when(dict(key="pin_ritual_one_sound", board="Sound and the Soul", link=SITE,
 html=pin_page(f"""<div class="eye">Sound meditation · one minute</div>
<div class="t" style="font-size:96px;margin-top:34px">Follow one sound<br><span class="it" style="font-size:84px">to its end</span></div>
<div style="margin-top:30px">{ring(200, lit=['visionary'], stroke=INK, quiet='#CFCFCF')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln}">
{stepdiv(1,"Strike something that rings","A bell, a bowl, a glass, one piano key.",ln)}
{stepdiv(2,"Stay with it","Listen as it thins, and keep listening.",ln)}
{stepdiv(3,"Find the last of it","Where does the sound stop and the quiet begin?",ln)}</div>""", IVORY, INK, "thesoulchords.com"),
 title="Follow one sound to its end: a one-minute sound meditation with a bell, a bowl or a glass",
 desc="A one-minute sound meditation for anyone: strike something that rings, a bell, a singing bowl, a glass or a single piano key, and follow the sound until you can’t tell it from the quiet. Then do it once more. A simple listening practice for the soul."), "2026-12-10T20:10"))

# 8 Fri 11 am: palette, the Architect
palette_pin("architect", "They find the elegant solution, and bring calm order where there was chaos.", "2026-12-11T09:10")

# 9 Fri 11 pm: quote, Kepler
quote_pin("pin_quote_kepler", "The movements of the heavens are nothing but an everlasting harmony, made for the mind and not the voice.", "Kepler · Harmony of the World · 1619",
 "“The movements of the heavens are an everlasting harmony.” Kepler on the music of the spheres",
 "In 1619 the astronomer Johannes Kepler measured the planets’ speeds, compared them as musical intervals, and wrote that the movements of the heavens are nothing but an everlasting harmony, one for the mind and not the voice. The music of the spheres, two thousand years after Pythagoras.",
 "2026-12-11T20:10", 66)

# 10 Sat 12 am: Mathematics, the three ratios re-made tall
def tall(r, nm, lo, hi, chi):
    return f"""<div style="display:flex;align-items:center;gap:44px;padding:34px 0;border-bottom:1px solid {ln};text-align:left">
<div style="width:230px;flex:none"><div class="t" style="font-size:108px">{r}</div><div class="it" style="font-size:40px;margin-top:6px">{nm}</div></div>{pair(lo, hi, CC[4], chi, 530, 74)}</div>"""
PINS.append(when(dict(key="pin_ratios", board="Music of the Spheres", link=SITE,
 html=pin_page(f"""<div class="eye">The mathematics of harmony</div>
<div class="t" style="font-size:96px;margin-top:30px">Why harmony<br><span class="it" style="font-size:80px">sounds like harmony</span></div>
<div style="width:100%;margin-top:34px;border-top:1px solid {ln}">{tall('2:1','the octave',1,2,INK)}{tall('3:2','the fifth',2,3,GG[4])}{tall('4:3','the fourth',3,4,FF[4])}</div>
<div class="b" style="font-size:36px;margin-top:34px;max-width:780px">In simple ratios, two waves keep arriving together, and the ear hears rest.</div>""", IVORY, INK, "thesoulchords.com"),
 title="Why harmony sounds like harmony: the octave, fifth and fourth as waves (2:1, 3:2, 4:3)",
 desc="Two notes sound at rest together when their waves keep meeting. In the octave (2:1) they meet on every wave of the lower note, in the fifth (3:2) on every second, in the fourth (4:3) on every third. Pythagoras’s three ratios drawn as sound waves: the mathematics of music and the music of the spheres."), "2026-12-12T09:10"))

# 11 Sat 12 pm: palette, the Noble
palette_pin("noble", "They carry an inner compass of fairness, and notice who is left out of the room.", "2026-12-12T20:10")

# 12 Sun 13 am: the colour wheel of sound
reuse("pin_wheel", "2026-12-13T09:10")

# 13 Sun 13 pm: ritual, choose a note for the week
PINS.append(when(dict(key="pin_ritual_week_note", board="Morning Rituals", link=f"{SITE}/archetypes",
 html=pin_page(f"""<div class="eye">Weekly ritual · five minutes</div>
<div class="t" style="font-size:96px;margin-top:34px">Choose a note<br><span class="it" style="font-size:84px">for the week</span></div>
<div style="margin-top:30px">{ring(220, all_on=True, stroke='#fff')}</div>
<div style="width:100%;margin-top:20px;border-top:1px solid {ln2}">
{stepdiv(1,"Listen to all twelve","On Sunday evening, one after another.",ln2)}
{stepdiv(2,"Notice which one stays","The one you’d like to hear again.",ln2)}
{stepdiv(3,"Wake with it","One minute each morning, Monday to Sunday.",ln2)}</div>""", BLACK, "#fff", "Hear the twelve · thesoulchords.com"),
 title="Choose a note for the week: a Sunday evening sound ritual for calmer mornings",
 desc="A small Sunday ritual: listen to the twelve soul notes one after another, notice which one you’d like to hear again, and let it be the first sound of your morning all week. One minute a day, the way the Pythagoreans began each day with a gentle melody."), "2026-12-13T20:10"))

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
        if pin["html"]:
            f = tmp / f"{pin['key']}.html"; f.write_text(pin["html"])
            pg.goto(f.as_uri()); pg.wait_for_timeout(300)
            over = pg.evaluate("(()=>{const a=document.querySelector('.f'),u=document.querySelector('.url').getBoundingClientRect().top;return [Math.max(...[...a.children].map(e=>e.getBoundingClientRect().bottom))-u, a.scrollWidth-1000]})()")
            if over[0] > -10 or over[1] > 0: print("CHECK overflow", pin["key"], over)
            pg.screenshot(path=str(OUT / f"{pin['key']}.jpg"), type="jpeg", quality=92)
        manifest["pins"].append({k: v for k, v in pin.items() if k != "html"} | {"file": f"{pin['key']}.jpg"})
    b.close()
_r = """The Pythagoreans played a gentle melody at dawn, so the soul could leave sleep and meet the day well-tuned.

This week, two notes together: C and G, the open fifth, 264 and 395.56 Hz. Pythagoras heard it in the ratio 3:2. Breathe inside it for one minute before the day begins. Which note would you wake to?

Find your chord · """
manifest["reel"] = {"file": "media/attunements/morning_attunement_open_fifth_C_G.mp4", "ig": _r + "link in bio", "fb": _r + "thesoulchords.com"}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
print(sum(len(m["files"]) for m in manifest["feed"]), "slides,", len(PINS), "pins")
