#!/usr/bin/env python3
"""Cardboard cut templates, 1:1 on A4, as SVG pages + one multi-page PDF.

Run:  python3 hardware/tools/build_templates.py
Print the PDF at 100 % / "Actual size" (NOT "fit to page") and check the
50 mm bar on each page with a ruler before cutting.
Numbers mirror hardware/cad/feeder.scad.
"""
import os, math
import numpy as np, cairosvg
from pypdf import PdfWriter, PdfReader

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HW, "templates"); os.makedirs(OUT, exist_ok=True)

INK, FOLD, GLUE, GUIDE, HOLE = "#111", "#1f5fbf", "#f3d9a8", "#b44", "#fff"
TAB = 7  # glue tab depth

class Part:
    def __init__(self, code, name, qty, mat, w, h):
        self.code, self.name, self.qty, self.mat, self.w, self.h = code, name, qty, mat, w, h
        self.el = []       # svg elements in part-local mm coords (0,0 top-left)
        self.minx = self.miny = 0
    def poly(self, pts, cls="cut", fill="none"):
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"
        self.el.append(f'<path d="{d}" class="{cls}" fill="{fill}"/>')
    def rect(self, x, y, w, h, cls="cut", fill="none"):
        self.poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], cls, fill)
    def line(self, x1, y1, x2, y2, cls="fold"):
        self.el.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="{cls}"/>')
    def circle(self, cx, cy, r, cls="cut", fill=HOLE):
        self.el.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" class="{cls}" fill="{fill}"/>')
    def text(self, x, y, s, size=3, anchor="middle", color="#444", rot=0):
        tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
        self.el.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{tr}>{s}</text>')

def rect_part(code, name, qty, mat, w, h, fill="#fff"):
    p = Part(code, name, qty, mat, w, h); p.rect(0, 0, w, h, fill=fill); return p

def tab(p, a, b, depth=TAB, inward_ref=None):
    """Glue tab on edge a->b, on the side away from inward_ref point."""
    a, b = np.array(a, float), np.array(b, float)
    e = b - a; L = np.linalg.norm(e); u = e / L; n = np.array([-u[1], u[0]])
    if inward_ref is not None and np.dot(np.array(inward_ref) - a, n) > 0: n = -n
    ch = min(depth, L / 3)
    pts = [a, a + n*depth + u*ch, b + n*depth - u*ch, b]
    p.poly([tuple(q) for q in pts], "cut", GLUE)
    p.line(*a, *b, cls="fold")

def unfold(quad):
    """3D planar quad -> 2D, first edge along +x, rest of face at +y."""
    P = [np.array(q, float) for q in quad]
    u = (P[1] - P[0]); u /= np.linalg.norm(u)
    w = P[3] - P[0]; v = w - np.dot(w, u) * u; v /= np.linalg.norm(v)
    return [(float(np.dot(q - P[0], u)), float(np.dot(q - P[0], v))) for q in P]

def face_part(code, name, qty, quad, tabs, note=""):
    pts = unfold(quad)
    xs = [x for x, _ in pts]; ys = [y for _, y in pts]
    ox, oy = -min(xs) + TAB, -min(ys) + TAB
    pts = [(x + ox, y + oy) for x, y in pts]
    p = Part(code, name, qty, "T", max(xs) - min(xs) + 2*TAB, max(ys) - min(ys) + 2*TAB)
    cx = sum(x for x, _ in pts) / 4; cy = sum(y for _, y in pts) / 4
    edges = [(pts[i], pts[(i+1) % 4]) for i in range(4)]
    # draw face edges as cut where no tab
    for i, (a, b) in enumerate(edges):
        if i not in tabs: p.line(*a, *b, cls="cut")
    for i in tabs: tab(p, *edges[i], inward_ref=(cx, cy))
    if note: p.text(cx, cy, note, 3)
    return p

parts = []
# ------------------------------------------------------------ corrugated ---
fl = rect_part("C1", "Floor plate", 1, "C", 90, 115)
fl.rect(31, 3, 28, 22, fill=HOLE); fl.text(45, 16, "cut out", 2.6)
fl.text(15, 8, "FRONT", 3, color=GUIDE)
fl.line(0, 75, 90, 75, "guide"); fl.text(45, 73.5, "tower back wall goes here", 2.6, color=GUIDE)
fl.line(0, 30, 90, 30, "guide")
fl.rect(15, 27, 60, 17, "guide"); fl.text(45, 37, "clamp underneath", 2.6, color=GUIDE); fl.text(45, 49, "dotted line above = inner face of the glass", 2.3, color=GUIDE)
fl.text(45, 97, "ESP32 bay", 3, color=GUIDE)
parts.append(fl)

fw = rect_part("C2", "Tower front wall (water side)", 1, "C", 90, 143)
fw.text(45, 70, "FRONT WALL", 4); fw.text(45, 140, "bottom edge (on floor)", 2.6, color=GUIDE)
parts.append(fw)

bw = rect_part("C3", "Tower back wall", 1, "C", 90, 143)
bw.rect(15, 143 - 67, 60, 62, fill=HOLE); bw.text(45, 108, "cut out: access window", 2.8)
bw.text(45, 40, "BACK WALL", 4); bw.text(45, 140.5, "bottom edge", 2.4, color=GUIDE)
parts.append(bw)

sw = rect_part("C4", "Tower side wall", 2, "C", 69, 143)
sw.line(0, 143 - 30, 69, 143 - 30, "guide"); sw.text(34.5, 143 - 31, "shelf underside", 2.6, color=GUIDE)
sw.line(0, 143 - 103, 69, 143 - 103, "guide"); sw.text(34.5, 143 - 104, "funnel top edge", 2.6, color=GUIDE)
sw.text(3, 70, "back", 2.6, color=GUIDE, rot=-90); sw.text(66, 70, "front", 2.6, color=GUIDE, rot=90)
parts.append(sw)

sh = rect_part("C5", "Servo shelf", 1, "C", 84, 69)
# shelf coords: x = 42 + X, y = 27 - Y (front at top)
sh.rect(42 - 10.5, 27 - 26.5, 21, 21, fill=HOLE); sh.text(42, 13, "neck", 2.6)
sh.rect(42 - 6.3, 27 + 2.9, 12.6, 23.2, fill=HOLE); sh.text(42, 43, "servo", 2.2)
sh.circle(42, 27 + 9, 0.8, "guide", "none"); sh.text(54, 37, "shaft here", 2.4, color=GUIDE, anchor="start")
sh.text(15, 8, "FRONT", 3, color=GUIDE)
parts.append(sh)

parts.append(rect_part("C6", "Shelf support strip", 2, "C", 69, 8))

cl = rect_part("C7", "Rim clamp (fold into a U)", 1, "C", 60, 87)
cl.line(0, 45, 60, 45); cl.line(0, 62, 60, 62)
cl.text(30, 25, "outer leg (outside tank) 45", 2.8); cl.text(30, 55, "top 17", 2.8)
cl.text(30, 76, "inner leg (in tank) 25", 2.8)
parts.append(cl)

parts.append(rect_part("C8", "Shim (stack to fill the gap)", 3, "C", 60, 25))
parts.append(rect_part("C9", "Hopper lid, top", 1, "C", 90, 75))
lp = rect_part("C10", "Hopper lid, plug (glue under C9)", 1, "C", 83, 68); parts.append(lp)

bay = Part("C11", "ESP32 bay cover (fold, tape the corners)", 1, "C", 170, 67)
bay.poly([(40, 0), (130, 0), (130, 40), (170, 40), (170, 67), (0, 67), (0, 40), (40, 40)], "cut")
bay.line(40, 40, 130, 40); bay.line(40, 40, 40, 67); bay.line(130, 40, 130, 67)
bay.rect(79, 59, 12, 8, fill=HOLE); bay.text(85, 57.5, "USB", 2.4)
bay.text(85, 20, "top (40 deep)", 3); bay.text(85, 52, "back", 3)
bay.text(20, 55, "side", 3); bay.text(150, 55, "side", 3)
bay.text(85, 31, "open side faces the tower", 2.4, color=GUIDE)
parts.append(bay)

ad = rect_part("C12", "Lid adapter plate (option 2 only)", 1, "C", 90, 115)
ad.rect(35, 4, 20, 20, fill=HOLE); ad.text(26, 12, "FRONT", 3, color=GUIDE)
for x, y in [(3, 3), (72, 3), (3, 97), (72, 97)]: ad.rect(x, y, 15, 15, "guide")
ad.text(45, 60, "glue feet in the 4 corners", 2.8, color=GUIDE)
parts.append(ad)

# ------------------------------------------------------------ thin card ---
zt, zb = 106, 46
funnel = {
    "back":  [(-42, -42, zt), (42, -42, zt), (10, 6, zb), (-10, 6, zb)],
    "front": [(42, 27, zt), (-42, 27, zt), (-10, 26, zb), (10, 26, zb)],
    "right": [(42, -42, zt), (42, 27, zt), (10, 26, zb), (10, 6, zb)],
    "left":  [(-42, 27, zt), (-42, -42, zt), (-10, 6, zb), (-10, 26, zb)],
}
parts.append(face_part("T1", "Funnel back face", 1, funnel["back"], [0, 2], "BACK"))
parts.append(face_part("T2", "Funnel front face", 1, funnel["front"], [0, 2], "FRONT"))
parts.append(face_part("T3", "Funnel right face", 1, funnel["right"], [0, 1, 2, 3], "RIGHT"))
parts.append(face_part("T4", "Funnel left face", 1, funnel["left"], [0, 1, 2, 3], "LEFT"))

def tube(code, name, qty, side, h):
    p = Part(code, name, qty, "T", 4*side + 8, h)
    p.poly([(0, 0), (4*side, 0), (4*side + 8, 2), (4*side + 8, h - 2), (4*side, h), (0, h)], "cut")
    p.rect(4*side, 0, 8, h, "none", GLUE)
    for i in range(1, 5): p.line(i*side, 0, i*side, h)
    return p
nk = tube("T5", "Neck (20 mm square tube)", 1, 20, 26)
nk.text(40, 14, "bottom edge stops 1 mm above the paddle", 2.4); parts.append(nk)
parts.append(tube("T6", "Drop tube (opt. 2)", 1, 20, 23))

pd = Part("T7", "Paddle (cut 3, stack)", 3, "T", 28, 47)
# hull of circle r8 at (14,8) and r14 at (14,33)
c1, r1, c2, r2 = (14, 8), 8, (14, 33), 14
d = c2[1] - c1[1]; a = math.asin((r2 - r1) / d)
pts = []
for ang in np.linspace(math.pi + a, 2*math.pi - a, 20):   # small circle (top)
    pts.append((c1[0] + r1*math.cos(ang), c1[1] + r1*math.sin(ang)))
for ang in np.linspace(-a, math.pi + a, 40):              # big circle (bottom)
    pts.append((c2[0] + r2*math.cos(ang), c2[1] + r2*math.sin(ang)))
pd.poly(pts, "cut", "#fff")
pd.circle(14, 8, 1, "cut"); pd.text(14, 15.5, "shaft", 2.2)
pd.circle(14, 33, 9, "guide", "none"); pd.text(14, 34, "covers neck", 2.2)
parts.append(pd)

ch = {   # slot chute: top (y 5..27, x +-14) at z=3 -> bottom (y 4..12, x +-18) at z=-45
    "back":  [(-15, 4, 3), (15, 4, 3), (19, 3, -45), (-19, 3, -45)],
    "front": [(15, 28, 3), (-15, 28, 3), (-19, 13, -45), (19, 13, -45)],
    "right": [(15, 4, 3), (15, 28, 3), (19, 13, -45), (19, 3, -45)],
    "left":  [(-15, 28, 3), (-15, 4, 3), (-19, 3, -45), (-19, 13, -45)],
}
parts.append(face_part("T8", "Chute back (opt. 3)", 1, ch["back"], [0], "BACK"))
parts.append(face_part("T9", "Chute front (opt. 3)", 1, ch["front"], [0], "FRONT"))
parts.append(face_part("T10", "Chute right (opt. 3)", 1, ch["right"], [0, 1, 3], "R"))
parts.append(face_part("T11", "Chute left (opt. 3)", 1, ch["left"], [0, 1, 3], "L"))

for i, dmm in enumerate([6, 8, 10]):
    p = rect_part(f"T{12+i}", f"Reducer Ø{dmm}", 1, "T", 20, 20)
    p.circle(10, 10, dmm/2); parts.append(p)

# ------------------------------------------------------------ packing -----
PW, PH, M, TOP, BOT = 210, 297, 10, 26, 22
LABEL = 6; PAD = 5
MATS = {"C": "Corrugated cardboard (about 3 mm)", "T": "Thin card (cereal box, about 0.5–1 mm)"}

def pack(items):
    pages, cur, x, y, rowh = [], [], M, TOP, 0
    for p in items:
        lab = len(p.code + p.name) + 4
        w, h = max(p.w + 2, lab * 1.85), p.h + LABEL + 4
        if x + w > PW - M:
            x, y, rowh = M, y + rowh + PAD, 0
        if y + h > PH - BOT:
            pages.append(cur); cur, x, y, rowh = [], M, TOP, 0
        cur.append((p, x + 1, y + LABEL)); x += w + PAD; rowh = max(rowh, h)
    if cur: pages.append(cur)
    return pages

STYLE = f"""<style>
 text{{font-family:'DejaVu Sans',Arial,sans-serif}}
 .cut{{stroke:{INK};stroke-width:0.35}} .fold{{stroke:{FOLD};stroke-width:0.35;stroke-dasharray:3 1.5}}
 .guide{{stroke:{GUIDE};stroke-width:0.25;stroke-dasharray:1 1;fill:none}}
</style>"""

def render_page(entries, n, total, mat):
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">',
         STYLE, f'<rect width="{PW}" height="{PH}" fill="#fff"/>',
         f'<text x="{M}" y="12" font-size="5" font-weight="bold" fill="#111">Fish feeder cardboard templates · page {n} of {total}</text>',
         f'<text x="{M}" y="16.5" font-size="3.2" fill="#555">Material: {MATS[mat]}. Print at 100 % (Actual size), not "fit to page".</text>',
         f'<text x="{M}" y="20.5" font-size="3" fill="#555">Score and fold the dashed blue lines. Glue on the tan tabs. Red dotted lines are guides, not cuts.</text>']
    for p, x, y in entries:
        s.append(f'<text x="{x}" y="{y-2}" font-size="3.2" font-weight="bold" fill="#111">{p.code} {p.name}'
                 f'{"  ×" + str(p.qty) if p.qty > 1 else ""}</text>')
        s.append(f'<g transform="translate({x} {y})">' + "".join(p.el) + "</g>")
    by = PH - 12
    s.append(f'<rect x="{M}" y="{by}" width="50" height="3" fill="#111"/>'
             f'<text x="{M+53}" y="{by+2.6}" font-size="3" fill="#111">← this bar must measure exactly 50 mm</text>'
             f'<line x1="128" y1="{by+1.5}" x2="138" y2="{by+1.5}" class="cut"/><text x="140" y="{by+2.6}" font-size="3">cut</text>'
             f'<line x1="150" y1="{by+1.5}" x2="160" y2="{by+1.5}" class="fold"/><text x="162" y="{by+2.6}" font-size="3">fold</text>'
             f'<rect x="172" y="{by}" width="8" height="3" fill="{GLUE}" stroke="#111" stroke-width="0.2"/><text x="182" y="{by+2.6}" font-size="3">glue</text>')
    s.append("</svg>")
    return "\n".join(s)

if __name__ == "__main__":
    for f in os.listdir(OUT):
        if f.startswith("page_") or f.endswith(".pdf"): os.remove(os.path.join(OUT, f))
    allpages = []
    for mat in ["C", "T"]:
        items = [p for p in parts if p.mat == mat]
        expanded = []
        for p in items:   # repeat parts with qty>1 only when they are big (small ones: cut several)
            expanded += [p] * (p.qty if p.w * p.h > 3000 else 1)
        expanded.sort(key=lambda p: -p.h)
        for pg in pack(expanded): allpages.append((mat, pg))
    w = PdfWriter(); tmp = []
    for i, (mat, pg) in enumerate(allpages, 1):
        svg = render_page(pg, i, len(allpages), mat)
        path = os.path.join(OUT, f"page_{i:02d}.svg"); open(path, "w").write(svg)
        pdf = path[:-4] + ".pdf"; cairosvg.svg2pdf(bytestring=svg.encode(), write_to=pdf); tmp.append(pdf)
    for p in tmp:
        for pg in PdfReader(p).pages: w.add_page(pg)
        os.remove(p)
    w.write(os.path.join(OUT, "cardboard_templates_A4.pdf"))
    print(len(allpages), "pages")
