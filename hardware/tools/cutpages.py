"""Cut pages for the simple guide: every piece with its length on each edge (cm)."""
import math
import build_templates as bt
from dimdraw import Dwg, fmt, RED, GRN, INK, FOLD, GREY, TAN

CARD, THIN = "#ecd3ad", "#f6ead3"


def rect(w, h):
    return [(0, 0), (w, 0), (w, h), (0, h)]


def tile(title, qty, d, notes=""):
    q = f'<span class="qty">×{qty}</span>' if qty > 1 else ""
    n = f'<div class="note">{notes}</div>' if notes else ""
    return f'<div class="tile"><div class="th"><b>{title}</b>{q}</div>{d.svg()}{n}</div>'


def pencil(d, y, w, label, x0=0):
    d.line((x0, y), (w, y), GREY, 0.35, (1.2, 0.9))
    d.text(((x0 + w) / 2, y - d.u(2.0)), label, 2.4, GREY, bold=False)


def fold(d, a, b):
    d.line(a, b, FOLD, 0.45, (2.2, 1.4))


def wall(S, w, h, fill=CARD, word=None):
    d = Dwg(S); d.poly(rect(w, h), fill); d.edges(rect(w, h))
    if word: d.text((w / 2, h / 2), word, 3.0, GREY, bold=False, halo=False)
    return d


# ---------------------------------------------------------------- pieces ----
def floor(S):
    d = wall(S, 90, 115)
    d.text((45, 115 - d.u(3)), "back", 2.4, GREY, bold=False, halo=False)
    d.text((15, 7), "FRONT", 2.4, GREY, bold=False, halo=False)
    pencil(d, 30, 90, "pencil line", 0); pencil(d, 75, 90, "pencil line: back wall goes here", 0)
    d.vdim(0, 30, 74, right=False); d.vdim(0, 75, 85, right=False)
    d.hole(31, 3, 28, 22, 90, 115, "top", "in", lx=14)
    return d


def back(S):
    d = wall(S, 90, 143, word="back wall")
    d.hole(15, 76, 60, 62, 90, 143, "bottom", "in", lx=107)
    return d


def side(S):
    d = wall(S, 69, 143, word="side wall")
    pencil(d, 113, 69, "line: top of the strip"); pencil(d, 40, 69, "line: top of the funnel")
    d.vdim(113, 143, 12); d.vdim(40, 143, 50)
    d.text((34.5, 136), "bottom", 2.4, GREY, bold=False, halo=False)
    return d


def shelf(S):
    pts = [(0, 0), (31.5, 0), (31.5, 21), (52.5, 21), (52.5, 0), (84, 0), (84, 69), (0, 69)]
    d = Dwg(S); d.poly(pts, CARD)
    d.edges(pts, ["dim", None, "dim", "text", "dim", "dim", "dim", "dim"])
    d.hole(35.7, 29.9, 12.6, 23.2, 84, 69, "bottom", "in", lx=36)
    d.circle((42, 36), 0.9, "none", GREY, 0.3)
    d.text((72, 62), "back", 2.4, GREY, bold=False, halo=False)
    return d


def clamp(S):
    d = wall(S, 60, 87)
    fold(d, (0, 45), (60, 45)); fold(d, (0, 62), (60, 62))
    d.vdim(0, 45, 8); d.vdim(0, 62, 40)
    d.text((22, 30), "outside the tank", 2.4, GREY, bold=False, halo=False)
    d.text((30, 75), "inside the tank", 2.4, GREY, bold=False, halo=False)
    return d


def cover(S):
    pts = [(40, 0), (130, 0), (130, 40), (170, 40), (170, 67), (0, 67), (0, 40), (40, 40)]
    d = Dwg(S); d.poly(pts, CARD)
    d.edges(pts, ["dim", "text", "dim", "dim", "dim", "dim", "dim", "text"])
    fold(d, (40, 40), (130, 40)); fold(d, (40, 40), (40, 67)); fold(d, (130, 40), (130, 67))
    d.hole(79, 59, 12, 8, 170, 67, None, "above", lx=59 + 4)
    d.text((85, 18), "top", 2.6, GREY, bold=False, halo=False)
    d.text((20, 52), "side", 2.6, GREY, bold=False, halo=False); d.text((150, 52), "side", 2.6, GREY, bold=False, halo=False)
    return d


def face(S, key, tabs):
    pts = bt.unfold(bt.funnel[key])
    d = Dwg(S)
    cx = sum(p[0] for p in pts) / 4; cy = sum(p[1] for p in pts) / 4
    for i in tabs:                         # tan glue flaps
        a, b = pts[i], pts[(i + 1) % 4]
        e = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*e); u = (e[0] / L, e[1] / L); n = (-u[1], u[0])
        if (cx - a[0]) * n[0] + (cy - a[1]) * n[1] > 0: n = (-n[0], -n[1])
        c = min(bt.TAB, L / 3)
        q = [a, (a[0] + n[0]*bt.TAB + u[0]*c, a[1] + n[1]*bt.TAB + u[1]*c),
             (b[0] + n[0]*bt.TAB - u[0]*c, b[1] + n[1]*bt.TAB - u[1]*c), b]
        d.poly(q, TAN)
    d.poly(pts, THIN)
    for i in tabs: fold(d, pts[i], pts[(i + 1) % 4])
    d.edges(pts, offs=[bt.TAB if i in tabs else 0 for i in range(4)])
    H = pts[2][1]; xl = min(pts[2][0], pts[3][0])
    d.vdim(0, H, (pts[2][0] + pts[3][0]) / 2, f"{fmt(H)} tall")
    d.hdim(0, xl, H - d.u(4), above=True) if xl > 3 else None
    return d


def neck(S):
    w, h = 88, 26
    pts = [(0, 0), (80, 0), (88, 2), (88, 24), (80, 26), (0, 26)]
    d = Dwg(S); d.poly([(80, 0), (88, 2), (88, 24), (80, 26)], TAN); d.poly(pts[:2] + [(80, 26), (0, 26)], THIN)
    d.dim((0, 26), (88, 26), (0, 1), 4.5); d.dim((0, 0), (0, 26), (-1, 0), 4.5)
    for i in range(1, 5): fold(d, (i * 20, 0), (i * 20, 26))
    for i in range(4): d.dim((i * 20, 0), (i * 20 + 20, 0), (0, -1), 3.5)
    d.text((84, -d.u(5.5)), "0.8", 3.2, RED)
    d.line((80, -d.u(1)), (80, -d.u(4.5)), RED, 0.2); d.line((88, -d.u(1)), (88, -d.u(4.5)), RED, 0.2)
    return d


def paddle(S):
    c1, r1, c2, r2 = (14, 8), 8, (14, 33), 14
    a = math.asin((r2 - r1) / 25)
    pts = [(c1[0] + r1*math.cos(t), c1[1] + r1*math.sin(t)) for t in [math.pi + a + (math.pi - 2*a) * i / 19 for i in range(20)]]
    pts += [(c2[0] + r2*math.cos(t), c2[1] + r2*math.sin(t)) for t in [-a + (math.pi + 2*a) * i / 39 for i in range(40)]]
    d = Dwg(S); d.poly(pts, THIN)
    d.circle(c1, 1, "#fff")
    d.dim((0, 47), (28, 47), (0, 1), 4.5)
    d.dim((0, 0), (0, 47), (-1, 0), 4.5)
    d.dim((6, 0), (22, 0), (0, -1), 4.5)
    d.vdim(8, 33, 14, "2.5")
    return d


# ---------------------------------------------------------------- pages -----
KEY = ('<div class="key"><b style="color:#c0392b">Red</b> = how long each edge is (cm). '
       '<b style="color:#1e8449">Green</b> = where a hole or line goes, measured from the edge. '
       'Dashed blue = fold, do not cut through. White = cut it out. Drawings are smaller than real size.</div>')


def pages():
    H = []
    S = 0.7
    H.append('<div class="page"><h2>Cut 1 · Floor and walls (cardboard box)</h2>' + KEY + '<div class="tiles">'
             + tile("Floor", 1, floor(S), "Hole: 3.1 cm from the left, 0.3 cm from the front.")
             + tile("Front wall", 1, wall(S, 90, 143, word="front wall"), "Plain, no holes.")
             + tile("Back wall", 1, back(S), "Window: 1.5 cm from the left, 0.5 cm up from the bottom.")
             + '</div></div>')
    H.append('<div class="page"><h2>Cut 2 · Side walls, servo shelf, clamp (cardboard box)</h2>' + KEY + '<div class="tiles">'
             + tile("Side wall", 2, side(0.62), "Cut 2 the same. Draw the 2 pencil lines on the inside.")
             + tile("Servo shelf", 1, shelf(0.8), "Notch 2.1 × 2.1 cm in the middle of the front edge. "
                    "Servo slot 3.55 cm from the left, 1.6 cm from the back edge. Hold your servo on it first: make the slot just big enough.")
             + tile("Clamp", 1, clamp(0.8), "Fold lines 4.5 cm and 6.2 cm from the top. Fold into a U.")
             + '</div></div>')
    S = 0.6
    H.append('<div class="page"><h2>Cut 3 · Lid, cover and small pieces (cardboard box)</h2>' + KEY + '<div class="tiles">'
             + tile("Lid", 1, wall(S, 90, 75, word="lid"))
             + tile("Lid plug", 1, wall(S, 83, 68, word="plug"), "Glue under the lid, in the middle.")
             + tile("Electronics cover", 1, cover(S), "T shape. USB notch 7.9 cm from the left, on the bottom edge. Fold the 3 dashed lines.")
             + tile("Shim", 3, wall(S, 60, 25), "Cut 3 the same.")
             + tile("Strip", 2, wall(S, 69, 8), "Cut 2 the same.")
             + '</div></div>')
    S = 0.56
    how = ('<div class="tip" style="font-size:11pt;max-width:62mm">How to draw a funnel piece:<br>'
           '1. Draw the top line.<br>2. From the middle of it, measure straight down the <b>tall</b> number.<br>'
           '3. Draw the bottom line there, starting the <b style="color:#1e8449">green</b> number from the left.<br>'
           '4. Join the corners. Check the slanted red sizes.<br>5. Add the tan glue flaps (0.7 cm).</div>')
    H.append('<div class="page"><h2>Cut 4 · Funnel (cereal box, thin card)</h2>' + KEY + '<div class="tiles">'
             + tile("Funnel back", 1, face(S, "back", [0, 2]))
             + tile("Funnel front", 1, face(S, "front", [0, 2]))
             + how
             + tile("Funnel right", 1, face(S, "right", [0, 1, 2, 3]))
             + tile("Funnel left", 1, face(S, "left", [0, 1, 2, 3]))
             + '</div></div>')
    H.append('<div class="page"><h2>Cut 5 · Neck and paddle (cereal box, thin card)</h2>' + KEY + '<div class="tiles">'
             + tile("Neck strip", 1, neck(1.0), "4 parts of 2 cm, then a 0.8 cm glue flap. Fold on the blue lines into a square tube.")
             + tile("Paddle", 3, paddle(1.4), "Draw a 1.6 cm circle at the top and a 2.8 cm circle below it, centres 2.5 cm apart. "
                    "Join the sides. Small hole for the servo screw in the top circle. Cut 3 and glue them together.")
             + '</div></div>')
    return H


CSS = """
.tiles { display: flex; flex-wrap: wrap; gap: 4mm 8mm; align-items: flex-start; align-content: flex-start; flex: 1 }
.tile { display: flex; flex-direction: column; gap: 1mm; align-items: flex-start }
.tile .th b { font-size: 13pt } .tile .note { font-size: 10pt; color: #3d4854; max-width: 70mm }
"""
