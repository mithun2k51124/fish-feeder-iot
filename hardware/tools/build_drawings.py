#!/usr/bin/env python3
"""Dimensioned 2D drawings (SVG + PDF) made from cross-sections of feeder.scad.

Run:  python3 hardware/tools/build_drawings.py
Needs: openscad, cairosvg.
The numbers used for dimension labels mirror the variables in feeder.scad;
change both together.
"""
import os, re, subprocess, tempfile
import cairosvg

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAD = os.path.join(HW, "cad", "feeder.scad")
OUT = os.path.join(HW, "drawings"); os.makedirs(OUT, exist_ok=True)
TMP = tempfile.mkdtemp()

# --- mirrors feeder.scad --------------------------------------------------
t, W, y_front, y_back, y_rear, tower_top = 3, 90, 30, -45, -85, 146
y_out, neck, y_shaft, shelf_z = 16, 18, -9, 33
gap, leg_in, leg_out, clamp_w = 11, 25, 45, 60

VIEWS = {   # matrix maps (x,y,z) into the cut plane; cut at new z = 0
    "side":  "[[0,1,0,0],[0,0,1,0],[1,0,0,0],[0,0,0,1]]",          # YZ at x=0
    "front": f"[[1,0,0,0],[0,0,1,0],[0,1,0,{-y_out}],[0,0,0,1]]",   # XZ at y=16
    "top":   "[[1,0,0,0],[0,1,0,0],[0,0,1,{z}],[0,0,0,1]]",          # XY at height
}
_cache = {}
def section(expr, view, zcut=0):
    key = (expr, view, zcut)
    if key in _cache: return _cache[key]
    m = VIEWS[view].replace("{z}", str(-zcut))
    src = os.path.join(TMP, f"s{len(_cache)}.scad"); out = src[:-5] + ".svg"
    open(src, "w").write(f"use <{SCAD}>\n$fn=64;\nprojection(cut=true) multmatrix({m}) {expr};\n")
    r = subprocess.run(["openscad", "-o", out, src], capture_output=True, text=True)
    d = ""
    if os.path.exists(out):
        d = " ".join(re.findall(r'd="([^"]*)"', open(out).read())).replace("\n", " ")
    _cache[key] = d
    return d

C = dict(card="#c99a6c", card2="#b0845a", thin="#ead6b4", servo="#2f6fd8", horn="#f4f4f4",
         pcb="#2a2a2e", clamp="#8f6236", shim="#d9a978", gate="#e8782a", glass="#bfe3f2",
         water="#cfe6fb", lid="#d4e2ea", ink="#1d2a33", dim="#c0392b", faint="#7a8a96")

def core_list(z):
    T = f"translate([0,0,{z}])"
    return [(f"{T} floor_plate()", "card"), (f"{T} tower_front()", "card"),
            (f"{T} tower_back()", "card"), (f"{T} tower_sides()", "card2"),
            (f"{T} shelf()", "card2"), (f"{T} shelf_supports()", "card2"),
            (f"{T} neck_tube()", "thin"), (f"{T} funnel()", "thin"),
            (f"{T} hopper_lid()", "card2"), (f"{T} bay_cover()", "card2"),
            (f"{T} servo_sg90()", "servo"), (f"{T} esp32_board()", "pcb"),
            (f"{T} horn(0)", "horn"), (f"{T} paddle(0)", "gate")]

OPEN = [("glass_panel(6)", "glass"), ("rim_clamp()", "clamp"), ("shims(6)", "shim")] + core_list(3)
LID = [("glass_panel(6)", "glass"), ("tank_lid_top()", "lid"),
       ("translate([0,0,4]) lid_adapter()", "clamp")] + core_list(9)
CHUTE = [("glass_panel(6)", "glass"), ("tank_lid_inset()", "lid"), ("rim_clamp()", "clamp"),
         ("shims(6)", "shim"), ("slot_chute()", "thin")] + core_list(3)

def draw(parts, view, zcut=0, clip=None):
    out = []
    for expr, col in parts:
        d = section(expr, view, zcut)
        if d:
            out.append(f'<path d="{d}" fill="{C[col]}" stroke="{C["ink"]}" stroke-width="0.35" fill-rule="evenodd"/>')
    return "\n".join(out)

def water_rect(x0, x1, ztop=-30, zbot=-150):
    return f'<rect x="{x0}" y="{-ztop}" width="{x1-x0}" height="{ztop-zbot}" fill="{C["water"]}" opacity="0.8"/>'

# ---------- dimension helpers (svg coords: x right, y down = -z) ----------
def dim_h(x1, x2, y, text, ext_from=None):
    s = []
    if ext_from is not None:
        for x in (x1, x2):
            s.append(f'<line x1="{x}" y1="{ext_from}" x2="{x}" y2="{y + (1.5 if y > ext_from else -1.5)}" class="ext"/>')
    s.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="dim" marker-start="url(#a)" marker-end="url(#a)"/>')
    s.append(f'<text x="{(x1+x2)/2}" y="{y-1.2}" class="dt" text-anchor="middle">{text}</text>')
    return "".join(s)

def dim_v(y1, y2, x, text, ext_from=None, side="left"):
    s = []
    if ext_from is not None:
        for y in (y1, y2):
            s.append(f'<line x1="{ext_from}" y1="{y}" x2="{x + (1.5 if x > ext_from else -1.5)}" y2="{y}" class="ext"/>')
    s.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" class="dim" marker-start="url(#a)" marker-end="url(#a)"/>')
    ty = (y1 + y2) / 2
    s.append(f'<text x="{x-1.2}" y="{ty}" class="dt" text-anchor="middle" transform="rotate(-90 {x-1.2} {ty})">{text}</text>')
    return "".join(s)

def label(x, y, tx, ty, text, anchor="start"):
    return (f'<line x1="{x}" y1="{y}" x2="{tx}" y2="{ty}" class="lead"/><circle cx="{x}" cy="{y}" r="0.6" fill="{C["ink"]}"/>'
            f'<text x="{tx + (1 if anchor=="start" else -1)}" y="{ty+1.1}" class="lt" text-anchor="{anchor}">{text}</text>')

STYLE = f"""<style>
 .dim{{stroke:{C['dim']};stroke-width:0.25;fill:none}} .ext{{stroke:{C['dim']};stroke-width:0.18;fill:none}}
 .dt{{font:2.6px 'DejaVu Sans',Arial,sans-serif;fill:{C['dim']}}}
 .lead{{stroke:{C['ink']};stroke-width:0.2}}   .lt2{{font:3.9px 'DejaVu Sans',Arial,sans-serif;fill:{C['ink']}}} .dt2{{font:3.5px 'DejaVu Sans',Arial,sans-serif;fill:{C['dim']}}}
 .lt{{font:2.9px 'DejaVu Sans',Arial,sans-serif;fill:{C['ink']}}}
 .h{{font:bold 5px 'DejaVu Sans',Arial,sans-serif;fill:{C['ink']}}} .hs{{font:3.2px 'DejaVu Sans',Arial,sans-serif;fill:{C['faint']}}}
 .note{{font:2.8px 'DejaVu Sans',Arial,sans-serif;fill:{C['ink']}}} .ctr{{stroke:{C['faint']};stroke-width:0.2;stroke-dasharray:4 1 1 1}}
 .ghost{{fill:none;stroke:{C['gate']};stroke-width:0.4;stroke-dasharray:1.5 1}}
</style>
<defs><marker id="a" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
<path d="M0,0 L6,3 L0,6 z" fill="{C['dim']}"/></marker></defs>"""

def sheet(w, h, body, title, sub):
    tb = (f'<rect x="5" y="5" width="{w-10}" height="{h-10}" fill="none" stroke="{C["ink"]}" stroke-width="0.5"/>'
          f'<rect x="{w-125}" y="{h-25}" width="120" height="20" fill="#fff" stroke="{C["ink"]}" stroke-width="0.4"/>'
          f'<text x="{w-122}" y="{h-17}" class="h">{title}</text>'
          f'<text x="{w-122}" y="{h-10}" class="hs">{sub}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{STYLE}'
            f'<rect width="{w}" height="{h}" fill="#fff"/>{body}{tb}</svg>')

def g(tx, ty, inner, s=1.0):
    return f'<g transform="translate({tx} {ty}) scale({s})">{inner}</g>'

# ======================= Sheet 1: core, open-top =========================
def sheet1():
    Z = 3  # core floor bottom
    TOPZ = -(Z + tower_top + t)
    side = [f'<clipPath id="cA"><rect x="-150" y="-300" width="300" height="370"/></clipPath>',
            f'<g clip-path="url(#cA)">', water_rect(0, 60), draw(OPEN, "side"), '</g>',
            f'<line x1="{y_out}" y1="{TOPZ-4}" x2="{y_out}" y2="84" class="ctr"/>',
            dim_v(TOPZ, 0, -100, "152 overall height above glass", ext_from=-86),
            dim_h(0, y_front, TOPZ - 6, "30 over the water", ext_from=TOPZ),
            dim_h(y_back, y_front, TOPZ - 13, "75 tower", ext_from=TOPZ),
            dim_h(y_rear, y_front, TOPZ - 20, "115 floor depth", ext_from=-Z - 3),
            dim_h(0, y_out, 76, "16 outlet", ext_from=0),
            dim_h(y_shaft, y_out, 83, "25 shaft to outlet", ext_from=-(Z + 20)),
            dim_v(-(Z+shelf_z), -Z, 40, "33", ext_from=y_front),
            dim_v(0, leg_in, 9, "25"), dim_v(0, leg_out, -24, "45", ext_from=-14),
            dim_h(-gap, 0, -8, "11 gap"),
            label(0, -(Z+125), 40, -(Z+125), "Hopper (~250 ml)"),
            label(-20, -(Z+75), 40, -(Z+95), "Funnel, back slope 51°"),
            label(0, -(Z+38), 40, -(Z+70), "Neck 18×18"),
            label(-14, -(Z+48), -60, -(Z+110), "SG90 servo, upside down", "end"),
            label(-30, -(Z+34.5), -60, -(Z+100), "Servo shelf", "end"),
            label(12, -(Z+22), 40, -(Z+50), "Paddle gate (closed)"),
            label(16, -(Z+2), 40, -(Z+30), "Drop opening"),
            label(-65, -(Z+8), -80, -(Z+60), "ESP32 bay", "end"),
            label(-14, 20, -45, 12, "Rim clamp", "end"),
            label(-9, 26, -45, 24, "Shims fill the gap", "end"),
            label(-3, 60, -45, 62, "Glass 4–10 mm", "end"),
            label(30, 55, 45, 62, "Water"),
            f'<text x="-90" y="{TOPZ-30}" class="h">A  Side section (cut through the middle)</text>',
            f'<text x="-90" y="{TOPZ-24}" class="hs">Scale 1:1 · +Y points into the tank · all sizes in mm</text>']
    front = [draw(OPEN, "front"),
             dim_h(-W/2, W/2, TOPZ - 6, "90", ext_from=TOPZ),
             dim_h(-neck/2, neck/2, -(Z+14), "18", ext_from=-(Z+24)),
             f'<text x="0" y="-{Z+120}" class="lt" text-anchor="middle">Funnel sides slope 61°</text>',
             f'<text x="0" y="-{Z+28}" class="lt" text-anchor="middle">Paddle</text>',
             f'<text x="-45" y="{TOPZ-30}" class="h">B  Front section</text>',
             f'<text x="-45" y="{TOPZ-24}" class="hs">Cut at the outlet, 16 mm in from the glass</text>']
    zc = Z + 22   # paddle height
    topv_parts = [(e, c) for e, c in core_list(3) if "paddle" in e or "tower" in e or "shelf_supports" in e]
    top = [f'<g transform="scale(1,-1)">' + draw(topv_parts, "top", zc) +
           f'<path d="{section("translate([0,0,3]) paddle(90)", "top", zc)}" class="ghost"/>'
           f'<path d="{section("translate([0,0,3]) paddle(-90)", "top", zc)}" class="ghost"/>'
           f'<circle cx="0" cy="{y_shaft}" r="39" fill="none" stroke="{C["faint"]}" stroke-width="0.2" stroke-dasharray="1 1"/>'
           f'<line x1="-60" y1="0" x2="60" y2="0" stroke="#5fa8c8" stroke-width="0.5" stroke-dasharray="3 1.5"/></g>',
           f'<text x="0" y="37" class="lt" text-anchor="middle">Closed (0°): covers the neck</text>',
           f'<text x="-26" y="-28" class="lt" text-anchor="middle">Open 90°</text>',
           f'<text x="26" y="-28" class="lt" text-anchor="middle">or this way</text>',
           f'<text x="46" y="-1" class="hs">glass (below)</text>',
           dim_h(-39, 0, 46, "R39 paddle swing", ext_from=y_shaft + 8),
           f'<text x="-48" y="-60" class="h">C  Top section at paddle height</text>',
           f'<text x="-48" y="-54" class="hs">Either swing direction clears the walls</text>']
    notes = ["HOW IT WORKS: food sits in the neck, resting on the paddle.",
             "feedNow() turns the servo to 90° for 0.7 s: the paddle swings",
             "aside, food falls through the drop opening into the water,",
             "then the servo returns to 0° and the paddle closes again.",
             "Fit the horn while the servo is at 0° (it goes there on boot)."]
    nt = "".join(f'<text x="0" y="{i*4.4}" class="note">{s}</text>' for i, s in enumerate(notes))
    body = g(108, 197, "".join(side)) + g(250, 197, "".join(front)) + g(358, 85, "".join(top)) + g(305, 160, nt)
    return sheet(420, 297, body, "Fish feeder · hopper + servo gate", "Sheet 1 of 2 · A3 · 1:1 · mm")

# ======================= Sheet 2: mounting options =======================
def sheet2():
    s = 0.75
    clip = '<clipPath id="c{i}"><rect x="-130" y="-170" width="230" height="232"/></clipPath>'
    def L(x, y, tx, ty, text, anchor="start"):
        return label(x, y, tx, ty, text, anchor).replace('class="lt"', 'class="lt2"')
    A = water_rect(0, 60) + draw(OPEN, "side")
    A += L(-12, 20, -40, 30, "Clamp hangs on glass", "end") + L(15, -8, 40, -20, "Food drops straight in")
    B = water_rect(0, 60) + draw(LID, "side")
    B += L(45, -2, 45, -25, "Tank lid") + L(16, 10, 35, 30, "Drop tube in a 32 mm hole")
    B += L(-80, -5, -95, 20, "Non-slip feet", "start")
    Cc = water_rect(20, 60, -35) + draw(CHUTE, "side")
    Cc += '<text x="24" y="12" class="lt2">Glass lid</text>' + L(8, 30, -20, 40, "Slot chute through the", "end")
    Cc += '<text x="-21" y="45.5" class="lt2" text-anchor="end">back cable gap</text>'
    Cc += dim_h(0, 20, 55, "≥14 mm gap", ext_from=20).replace('class="dt"', 'class="dt2"')
    heads = [("1  Open-top tank: rim clamp", "Hangs on the back or side glass. Covers only 30 mm."),
             ("2  Tank with lid: sit on the lid", "Over the feeding flap, or cut one 32 mm hole."),
             ("3  Lid you can't cut: side chute", "Clamp on the rim, chute drops behind the lid.")]
    body = ""
    for i, (inner, (h1, h2)) in enumerate(zip([A, B, Cc], heads)):
        x0 = 12 + i * 134
        body += g(x0 + 85, 152, clip.format(i=i) + f'<g clip-path="url(#c{i})">{inner}</g>', s)
        body += f'<text x="{x0}" y="20" class="h">{h1}</text><text x="{x0}" y="26" class="hs">{h2}</text>'
    body += '<line x1="12" y1="203" x2="408" y2="203" stroke="#ccd" stroke-width="0.3"/>'
    # clamp detail at 1.5:1
    det = f'<clipPath id="cd"><rect x="-30" y="-6" width="60" height="48"/></clipPath><g clip-path="url(#cd)">'
    det += draw([("glass_panel(6)", "glass"), ("rim_clamp()", "clamp"), ("shims(6)", "shim")], "side") + '</g>'
    det += dim_h(-gap, 0, -5, "11 gap") + dim_v(0, 45, -18, "45", ext_from=-14) + dim_v(0, 25, 8, "25")
    det += (label(-12, 30, 14, 40, "M4 hole (printed)") + label(-8, 25, 14, 30, "Shims") + label(-3, 15, 14, 18, "Glass")).replace('class="lt"', 'class="lt" style="font-size:2.2px"')
    body += g(60, 224, det, 1.2) + '<text x="15" y="214" class="h">Clamp detail 1.2:1</text>'
    rows = [("Glass", "Gap to fill", "Cardboard shims (3 mm)"), ("4 mm", "7 mm", "2 shims + 1 layer thin card"),
            ("5 mm", "6 mm", "2 shims"), ("6 mm", "5 mm", "1 shim + 2 layers thin card"),
            ("8 mm", "3 mm", "1 shim"), ("10 mm", "1 mm", "felt pad or foam tape only")]
    tb = '<text x="130" y="214" class="h">Which shims for your glass?</text>'
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            st = 'font-weight:bold' if i == 0 else ''
            tb += f'<text x="{130 + j*28}" y="{222 + i*5.5}" class="lt" style="{st}">{c}</text>'
    for i, n in enumerate(["Push the glass against the INNER leg, then fill the outside gap.",
                           "Put felt or foam tape on the inside faces: it grips and never scratches.",
                           "3D-printed clamp: skip shims, use an M4 thumbscrew and nut in the outer leg.",
                           "Framed tank with a thick plastic rim? Measure it and set gap in feeder.scad."]):
        tb += f'<text x="130" y="{258 + i*4.6}" class="note">{n}</text>'
    return sheet(420, 297, body + tb, "Fish feeder · mounting options", "Sheet 2 of 2 · A3 · views 1:1.33 · mm")

if __name__ == "__main__":
    from pypdf import PdfWriter, PdfReader
    pdfs = []
    for name, fn in [("sheet1_core_open_top", sheet1), ("sheet2_mounting_options", sheet2)]:
        svg = fn(); p = os.path.join(OUT, name + ".svg"); open(p, "w").write(svg)
        pdf = p[:-4] + ".pdf"; cairosvg.svg2pdf(bytestring=svg.encode(), write_to=pdf); pdfs.append(pdf)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=p[:-4] + ".png", output_width=2400)
        print("wrote", p)
    w = PdfWriter()
    for p in pdfs:
        for pg in PdfReader(p).pages: w.add_page(pg)
    w.write(os.path.join(OUT, "feeder_drawings_A3.pdf"))
    for p in pdfs: os.remove(p)
