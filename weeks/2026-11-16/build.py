"""Week of Monday 16 November 2026: feed slides and Pinterest pins.

Run from anywhere: python3 weeks/2026-11-16/build.py
Writes JPEG (q92) into media/2026-11-16/ and a manifest.json beside them.
The Monday Reel is media/attunements/morning_attunement_C_wildling.mp4 (already rendered).
"""
import math, pathlib, json, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
F = (REPO / "engine/node_modules/@fontsource").resolve()
OUT = REPO / "media/2026-11-16"; OUT.mkdir(parents=True, exist_ok=True)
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
posts = []  # dict(key, day, series, title, slides, ig, fb)

# ---- Tue 17: The Notes, the Keystone (text from engine/note_page.html)
s, name, note, hz, col, fg = N[IDX["keystone"]]
quiet = 'rgba(17,17,17,.28)' if fg == '#111' else 'rgba(255,255,255,.35)'
posts.append(dict(key="keystone", series="The Notes", title="The Notes: the Keystone", slides=[
 page(f"""<div class="fr"><div class="eye">One of the twelve · {note} · {hz} Hz</div>
<div style="margin:56px 0 50px">{ring(420, lit=[s], stroke=fg, quiet=quiet, mono=fg)}</div>
<div class="h1" style="font-size:120px">The {name}</div>
<div class="it" style="font-size:48px;margin-top:22px;max-width:760px">Home and belonging</div></div>""", col, fg),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">In a life</div><div class="body">Keystones are the steady centre others lean on: the one called in a crisis, the glue of a family or a circle. Their presence feels like home.</div></div>""", col, fg, "2 / 4"),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">The growing edge</div><div class="body">Letting themselves be held too, the way a keystone stays in place only because the stones beside it press back.</div></div>""", col, fg, "3 / 4"),
 page(f"""<div class="fr"><div class="h1" style="font-size:96px">Is the {name}<br>one of your three?</div>
<div class="it" style="font-size:62px;margin-top:30px">Listen to yours.</div>
<div class="eye" style="margin-top:70px">Find your chord · link in bio</div></div>""", col, fg)],
 ig="""The Keystone · C♯ · 279.70 Hz

Home and belonging. Keystones are the steady centre others lean on, the glue of a family or a circle. Their growing edge is letting themselves be held too.

Is the Keystone one of your three? Find your chord · link in bio""",
 fb="""The Keystone · C♯ · 279.70 Hz

Home and belonging. Keystones are the steady centre others lean on, the glue of a family or a circle. Their growing edge is letting themselves be held too.

Is the Keystone one of your three? Find your chord · thesoulchords.com/note/keystone"""))

# ---- Thu 19: The Twelve at a dinner party
dinner = {
 "wildling":"Brought flowers from their own garden and knows where every herb in the soup was grown. Ends up outside, showing someone the moon.",
 "keystone":"Remembered who can’t eat what, saved you a seat, and quietly made sure the new guest had someone to talk to.",
 "beacon":"Tells the story that gets the whole table laughing. Somehow the evening only really starts when they arrive.",
 "manifestor":"Seats two strangers side by side. By dessert they’ve swapped numbers and started planning something.",
 "wayshower":"First to try the unfamiliar dish, first to raise a glass, first to say what everyone was quietly thinking.",
 "noble":"Notices the guest who hasn’t spoken yet and makes room for them. Makes sure everyone is served before they are.",
 "mirror":"Asks you one good question. You spend the rest of the night realizing what you actually think.",
 "visionary":"Can already see next year’s dinner: a longer table, a later night, half these people old friends by then.",
 "alchemist":"The room was a little tense before they sat down. Somehow, now, it isn’t. No one can say what changed.",
 "architect":"Rearranged the table so everyone can hear everyone. Also, the dishes are already done.",
 "activator":"Said something offhand over coffee that one guest will still be thinking about next spring.",
 "portal":"Started humming a tune nobody knew. By midnight the whole table was singing it.",
}
slides = [page(f"""<div class="fr"><div>{ring(330, all_on=True)}</div><div class="eye" style="margin-top:58px">A series</div>
<div class="h1" style="font-size:112px;margin-top:22px">The twelve<br><span class="it" style="font-size:92px">at a dinner party</span></div>
<div class="sm" style="margin-top:40px;color:#555">Same table. Same meal. Twelve ways love moves.</div>
<div class="eye" style="margin-top:60px;font-size:20px">Swipe →</div></div>""")]
for k, n in enumerate(N):
    slides.append(page(f"""<div class="fr"><div class="eye">{n[2]} · {n[3]} Hz</div>
<div style="margin-top:40px">{ring(240, lit=[n[0]])}</div>
<div class="h1" style="font-size:96px;margin-top:40px">The {n[1]}</div>
<div style="width:70px;height:2.5px;background:{n[4]};margin:38px auto 42px"></div>
<div class="body" style="font-size:52px">{dinner[n[0]]}</div></div>""", n=f"{k+2:02d} / 14"))
slides.append(CTA())
posts.append(dict(key="dinner", series="The Twelve as…", title="The Twelve at a dinner party", slides=slides,
 ig="""The twelve at a dinner party. Same table, same meal, twelve ways love moves.

Who is at your table? Which one are you? Tell us in the comments.

Find your chord · link in bio""",
 fb="""The twelve at a dinner party. Same table, same meal, twelve ways love moves.

Who is at your table? Which one are you? Tell us in the comments.

Find your chord · thesoulchords.com"""))

# ---- Sat 21: Ancient Voices, Ptolemy (Harmonics III; Source Library: https://sourcelibrary.org/q/BhLdZBf1obtcXYi0XYI)
bk, wt = "#111", "#fff"
posts.append(dict(key="ptolemy", series="Ancient Voices", title="Ancient Voices: Ptolemy on the melody at dawn", slides=[
 page("""<div class="fr"><div class="eye" style="margin-bottom:70px">Ancient voices · II</div>
<div class="it" style="font-size:84px;line-height:1.18">“On rising at dawn, touch only a gentle melody, before any task.”</div>
<div class="eye" style="margin-top:70px">The Pythagoreans, in Ptolemy · <i style="text-transform:none;letter-spacing:.05em;font-family:EBI">Harmonics</i> · c. 150</div></div>""", bk, wt),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">Who said it</div>
<div class="body" style="font-size:60px">Around 150, the astronomer Ptolemy wrote that the Pythagoreans began each day with music, so the soul could shake off the disturbance of sleep.</div></div>""", bk, wt, "2 / 4"),
 page("""<div class="fr"><div class="eye" style="margin-bottom:60px">What it means now</div>
<div class="body" style="font-size:62px">Before the phone, before the news: one gentle sound. The soul meets the day well-tuned.</div></div>""", bk, wt, "3 / 4"),
 CTA(bk, wt)],
 ig="""“On rising at dawn, touch only a gentle melody, before any task.” The Pythagoreans, as Ptolemy tells it, c. 150

They began each day with music, so the soul could leave the disturbance of sleep and meet the day well-tuned. What is the first sound of your morning?

Find your chord · link in bio""",
 fb="""“On rising at dawn, touch only a gentle melody, before any task.” The Pythagoreans, as Ptolemy tells it, c. 150

They began each day with music, so the soul could leave the disturbance of sleep and meet the day well-tuned. What is the first sound of your morning?

Find your chord · thesoulchords.com"""))

# ================================================================ PINS
PINS = []

def stepdiv(n, h, t, line):
    return f"""<div style="display:flex;gap:40px;text-align:left;padding:30px 0;border-bottom:1px solid {line}">
<div style="font-family:Corm;font-size:84px;width:70px;opacity:.6;line-height:1">{n}</div>
<div><div class="it" style="font-size:50px">{h}</div><div class="b" style="font-size:35px;margin-top:10px;opacity:.8">{t}</div></div></div>"""

# 1 ritual: one-minute breath with a single note (ivory)
ln = "rgba(0,0,0,.12)"
PINS.append(dict(key="pin_ritual_one_note", board="Morning Rituals", link=SITE,
 html=pin_page(f"""<div class="eye">Sound meditation · one minute</div>
<div class="t" style="font-size:94px;margin-top:34px">Breathe with<br>a single note</div>
<div style="margin-top:34px">{ring(220, lit=['wildling'], stroke=INK, quiet='#CFCFCF')}</div>
<div class="b" style="font-size:34px;margin-top:10px;opacity:.75">C · 264 Hz, or any clear tone you have</div>
<div style="width:100%;margin-top:30px;border-top:1px solid {ln}">
{stepdiv(1,"Let it ring","Strike a bowl, a fork or one piano key, and sit still.",ln)}
{stepdiv(2,"Inhale for four","Follow the sound as it swells and holds.",ln)}
{stepdiv(3,"Exhale for four","Let the breath fade with it. Repeat six times.",ln)}</div>""", IVORY, INK, "thesoulchords.com"),
 title="A one-minute sound meditation for your morning ritual: breathe with a single note",
 desc="A simple morning ritual: let one clear note ring, inhale for four as it swells, exhale for four as it fades, six times. We use C at 264 Hz, but any clear tone works. Every soul has a sound; this is a way to start listening to yours."))

# 2 quote: Ptolemy (black)
def quote_pin(key, q, who, title, desc, size=72):
    PINS.append(dict(key=key, board="Ancient Wisdom Quotes", link=SITE, title=title, desc=desc,
     html=pin_page(f"""<div style="flex:1"></div><div class="it" style="font-size:150px;line-height:.5;opacity:.5">“</div>
<div class="it" style="font-size:{size}px;line-height:1.22;margin-top:30px">{q}</div>
<div style="width:80px;height:2px;background:#fff;opacity:.6;margin:56px auto 40px"></div>
<div class="eye">{who}</div><div style="flex:1"></div>""", BLACK, "#fff", "thesoulchords.com")))

quote_pin("pin_quote_ptolemy", "On rising at dawn, touch only a gentle melody, before any task.",
 "The Pythagoreans, in Ptolemy · c. 150",
 "“On rising at dawn, touch only a gentle melody.” An ancient morning ritual from the Pythagoreans",
 "Ptolemy wrote in his Harmonics that the Pythagoreans began each day with a gentle melody, so the soul could shake off the disturbance of sleep and meet the day well-tuned. Ancient wisdom on sound, music and the soul.")
quote_pin("pin_quote_macrobius", "Every soul is captivated by musical sounds.",
 "Macrobius · c. 430",
 "“Every soul is captivated by musical sounds.” Macrobius on music and the soul",
 "Around 430, Macrobius wrote that every soul is captivated by music, and that every people on earth has its songs. Ancient wisdom on why music moves us, and on the music of the spheres.", 84)
quote_pin("pin_quote_agrippa", "The harmony of the soul lies in the right tuning and proportion of its powers.",
 "Agrippa · Occult Philosophy · 1533",
 "“The harmony of the soul lies in the right tuning and proportion of its powers.” Agrippa",
 "In 1533 Cornelius Agrippa wrote that the soul has a harmony of its own, like a well-tuned instrument: its consonance lies in the due proportion of its powers. A spiritual quote on harmony, sound and the soul.", 70)

# 3 palette: the Keystone
k = N[IDX["keystone"]]
PINS.append(dict(key="pin_palette_keystone", board="The 12 Soul Archetypes", link=f"{SITE}/note/keystone",
 html=pin_page(f"""<div class="eye">Soul archetype palette · C♯ · 279.70 Hz</div>
<div class="t" style="font-size:112px;margin-top:40px">The Keystone</div>
<div class="it" style="font-size:46px;margin-top:18px">Home and belonging</div>
<div style="width:560px;height:560px;border-radius:50%;background:{k[4]};margin-top:60px;display:flex;align-items:center;justify-content:center;flex-direction:column;color:#111">
<div style="font-family:Fig;font-size:30px;letter-spacing:.2em">{k[4]}</div>
<div style="font-family:Corm;font-size:40px;margin-top:10px">C♯ · 279.70 Hz</div></div>
<div class="b" style="font-size:38px;margin-top:56px;max-width:760px">The steady centre others lean on. Their presence feels like home.</div>""", IVORY, INK, "Hear the Keystone · thesoulchords.com"),
 title="The Keystone soul archetype colour palette: home and belonging, C♯ at 279.70 Hz",
 desc="The Keystone is the steady centre others lean on, the glue of a family or a circle. Its colour is #B06F57, and its note is C♯ at 279.70 Hz. One of twelve soul archetypes in The Soul Chords. Hear it, and find the three notes of your soul chord."))

# 4 which one are you? dinner party
short = {"wildling":"brought flowers from the garden","keystone":"saved you a seat","beacon":"got the whole table laughing",
 "manifestor":"seated the right strangers together","wayshower":"raised the first glass","noble":"made room for the quiet guest",
 "mirror":"asked the one good question","visionary":"already planning next year’s dinner","alchemist":"quietly settled the room",
 "architect":"rearranged the table so all can hear","activator":"said the thing you’ll remember","portal":"started the song everyone sang"}
rows = "".join(f"""<div style="display:flex;align-items:center;gap:22px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.12);text-align:left">
<span style="width:22px;height:22px;border-radius:50%;background:{n[4]};flex:none"></span>
<span style="font-family:Corm;font-size:38px;width:230px">{n[1]}</span>
<span class="it" style="font-size:31px;opacity:.82">{short[n[0]]}</span></div>""" for n in N)
PINS.append(dict(key="pin_which_dinner", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Which one are you?</div>
<div class="t" style="font-size:84px;margin-top:28px">The 12 soul archetypes<br><span class="it" style="font-size:72px">at a dinner party</span></div>
<div style="width:100%;margin-top:40px;border-top:1px solid rgba(255,255,255,.12)">{rows}</div>""", BLACK, "#fff", "Find your chord · thesoulchords.com"),
 title="Which soul archetype are you at a dinner party? The 12 soul notes at the table",
 desc="One saved you a seat, one got the table laughing, one asked the question you’re still thinking about. Twelve soul archetypes, twelve notes of the octave, twelve ways love moves at the same table. Which one are you? Find your soul chord, free."))

# 5 reference chart: the twelve soul colours
cells = "".join(f"""<div style="display:flex;flex-direction:column;align-items:center;gap:8px">
<div style="width:200px;height:118px;border-radius:14px;background:{n[4]};color:{n[5]};display:flex;align-items:flex-end;justify-content:center;padding-bottom:12px;font-family:Fig;font-size:20px;letter-spacing:.12em">{n[4]}</div>
<div style="font-family:Corm;font-size:34px;line-height:1">{n[1]}</div>
<div style="font-family:Fig;font-weight:300;font-size:20px;opacity:.65">{n[2]} · {n[3]} Hz</div></div>""" for n in N)
PINS.append(dict(key="pin_chart_colours", board="Sound and the Soul", link=f"{SITE}/archetypes",
 html=pin_page(f"""<div class="eye">A reference chart</div>
<div class="t" style="font-size:86px;margin-top:26px">The colours of<br>the 12 soul notes</div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px 36px;margin-top:40px">{cells}</div>""", IVORY, INK, "thesoulchords.com"),
 title="The colours of the 12 soul notes: a soul archetype colour chart from C to B",
 desc="Each of the twelve notes of the octave has its own colour in The Soul Chords: from the Wildling’s olive green at C, 264 Hz, to the Portal’s sea teal at B, 498.37 Hz. A palette of sound and colour for the twelve soul archetypes."))

# 6 Chord Geometry re-made tall
mini = lambda tri, nm: f'<div style="display:flex;flex-direction:column;align-items:center;gap:4px">{ring(260, lit=tri, tri=tri, sw=1.3, quiet="#CFCFCF")}<div class="it" style="font-size:38px">{nm}</div></div>'
PINS.append(dict(key="pin_geometry", board="Find Your Soul Chord", link=SITE,
 html=pin_page(f"""<div class="eye">Chord geometry</div>
<div class="t" style="font-size:96px;margin-top:30px">Twelve notes.<br><span class="it" style="font-size:78px">Any three make a chord.</span></div>
<div style="margin-top:36px">{ring(420, lit=['wildling','wayshower','visionary'], tri=['wildling','wayshower','visionary'], sw=1.6, quiet="#CFCFCF")}</div>
<div class="b" style="font-size:40px;margin-top:8px">220 chords. Only thirteen geometries.</div>
<div style="display:flex;gap:6px;margin-top:30px">{mini(['wildling','wayshower','visionary'],'Major')}{mini(['wildling','keystone','beacon'],'Cluster')}{mini(['manifestor','visionary','portal'],'Augmented')}</div>""", IVORY, INK, "What geometry is your chord? · thesoulchords.com"),
 title="What geometry is your soul chord? 220 chords, 13 geometries on the circle of twelve notes",
 desc="Place the twelve notes of the octave around a circle and any three make a triangle. There are 220 possible chords and only thirteen geometries: some open and bright, some close and rubbing. Find the three notes of your soul chord and the geometry they make."))

# 7 ritual: the open fifth (for Mon 23, ahead of next week's Reel)
ln2 = "rgba(255,255,255,.14)"
PINS.append(dict(key="pin_ritual_open_fifth", board="Morning Rituals", link=SITE,
 html=pin_page(f"""<div class="eye">Morning ritual · two notes</div>
<div class="t" style="font-size:96px;margin-top:34px">The open fifth</div>
<div class="it" style="font-size:48px;margin-top:14px">C and G, the sound of 3:2</div>
<div style="margin-top:30px">{ring(240, lit=['wildling','visionary'], stroke='#fff', quiet='#555')}</div>
<div style="width:100%;margin-top:10px;border-top:1px solid {ln2}">
{stepdiv(1,"Sound C, then G","264 Hz and 395.56 Hz, together.",ln2)}
{stepdiv(2,"Hear them meet","Two notes, one open, steady sound.",ln2)}
{stepdiv(3,"Breathe inside it","Four in, four out, until the sound fades.",ln2)}</div>""", BLACK, "#fff", "thesoulchords.com"),
 title="A two-note sound meditation: the open fifth, C and G, for a calm morning ritual",
 desc="Pythagoras found the fifth in the simple ratio 3:2, the most open harmony after the octave. Sound C at 264 Hz and G at 395.56 Hz together, and breathe inside the sound until it fades. A gentle morning ritual with sound, the music of the spheres made small."))

# 8 Music of the spheres: Boethius's three kinds of music
def tier(lat, en, line):
    return f"""<div style="padding:24px 0;border-bottom:1px solid rgba(0,0,0,.12)">
<div class="it" style="font-size:58px">{lat}</div><div style="font-family:Corm;font-size:42px;margin-top:6px">{en}</div>
<div style="font-family:Fig;font-weight:300;font-size:26px;opacity:.7;margin-top:8px">{line}</div></div>"""
PINS.append(dict(key="pin_three_musics", board="Music of the Spheres", link=SITE,
 html=pin_page(f"""<div class="eye">Boethius · c. 520</div>
<div class="t" style="font-size:94px;margin-top:30px">The three kinds<br>of music</div>
<div style="margin-top:20px">{ring(170, all_on=True, stroke=INK)}</div>
<div style="width:100%;margin-top:10px;border-top:1px solid rgba(0,0,0,.12)">
{tier("musica mundana","the music of the spheres","The harmony of the heavens and the seasons.")}
{tier("musica humana","the music inside a person","The harmony that tunes a soul.")}
{tier("musica instrumentalis","the music we play","Voices, strings and pipes.")}</div>""", IVORY, INK, "thesoulchords.com"),
 title="The music of the spheres: Boethius’s three kinds of music, mundana, humana, instrumentalis",
 desc="Around 520 the Roman philosopher Boethius named three kinds of music: musica mundana, the music of the spheres; musica humana, the music inside a person; and musica instrumentalis, the music we play. Fifteen centuries later, the idea still sings."))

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
