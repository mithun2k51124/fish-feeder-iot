#!/usr/bin/env python3
"""Printable step-by-step cardboard build manual (A4 PDF).

Run:  python3 hardware/tools/build_manual.py
Needs: build_templates.py outputs (hardware/templates/page_*.svg), the step
pictures in hardware/manual/img/, and Playwright with Chromium (Node).
"""
import os, sys, html, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_templates as bt

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(HW, "manual"); IMG = os.path.join(MAN, "img")
PARTS = {p.code: p for p in bt.parts}

# ------------------------------------------------------------------ helpers
def part_svg(code, max_w=62, extra_dims=()):
    """Small dimensioned drawing of one template part (sizes in mm)."""
    p = PARTS[code]
    m = 14
    w, h = p.w + 2*m, p.h + 2*m
    dims = (f'<line x1="{m}" y1="{m-6}" x2="{m+p.w}" y2="{m-6}" class="d" marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<text x="{m+p.w/2}" y="{m-8}" class="dt">{p.w:g}</text>'
            f'<line x1="{m-6}" y1="{m}" x2="{m-6}" y2="{m+p.h}" class="d" marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<text x="{m-8}" y="{m+p.h/2}" class="dt" transform="rotate(-90 {m-8} {m+p.h/2})">{p.h:g}</text>')
    for (x1, y1, x2, y2, t) in extra_dims:
        dims += (f'<line x1="{m+x1}" y1="{m+y1}" x2="{m+x2}" y2="{m+y2}" class="d2" marker-start="url(#a2)" marker-end="url(#a2)"/>'
                 f'<text x="{m+(x1+x2)/2 + (2 if x1==x2 else 0)}" y="{m+(y1+y2)/2 - (0 if x1==x2 else 1.2)}" class="dt2"'
                 f' text-anchor="{"start" if x1==x2 else "middle"}">{t}</text>')
    s = 1.0 if p.w + 2*m <= max_w * 1.6 else 1.0
    return (f'<svg class="pd" viewBox="0 0 {w:.1f} {h:.1f}" style="width:{min(max_w, w*0.75):.0f}mm">'
            '<defs><marker id="a" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,0 L6,3 L0,6 z" fill="#c0392b"/></marker>'
            '<marker id="a2" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,0 L6,3 L0,6 z" fill="#1f6f8b"/></marker></defs>'
            f'<g transform="translate({m} {m})">{"".join(p.el)}</g>{dims}</svg>')

def img(name, cap=""):
    return (f'<figure><img src="img/{name}.jpg" alt="{html.escape(cap)}">'
            + (f'<figcaption>{cap}</figcaption>' if cap else "") + '</figure>')

def tick(items):
    return "<ul class='tick'>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

# ------------------------------------------------------------------ cut list
CUT = [  # code, name, qty, material, size, holes/marks, build
 ("C1", "Floor plate", 1, "Corrugated", "90 × 115", "Drop hole 28 × 22; pencil guide lines", "All"),
 ("C2", "Tower front wall", 1, "Corrugated", "90 × 143", "None", "All"),
 ("C3", "Tower back wall", 1, "Corrugated", "90 × 143", "Window 60 × 62", "All"),
 ("C4", "Tower side wall", 2, "Corrugated", "69 × 143", "2 pencil lines", "All"),
 ("C5", "Servo shelf", 1, "Corrugated", "84 × 69", "Neck notch 21 × 21, servo slot 12.6 × 23.2", "All"),
 ("C6", "Shelf support strip", 2, "Corrugated", "69 × 8", "None", "All"),
 ("C7", "Rim clamp", 1, "Corrugated", "60 × 87", "2 fold lines", "1 and 3"),
 ("C8", "Shim", 3, "Corrugated", "60 × 25", "None", "1 and 3"),
 ("C9", "Hopper lid, top", 1, "Corrugated", "90 × 75", "None", "All"),
 ("C10", "Hopper lid, plug", 1, "Corrugated", "83 × 68", "None", "All"),
 ("C11", "ESP32 bay cover", 1, "Corrugated", "170 × 67 (folded net)", "3 fold lines, USB notch 12 × 8", "All"),
 ("C12", "Lid adapter plate", 1, "Corrugated", "90 × 115", "Hole 20 × 20", "2 only"),
 ("T1", "Funnel back face", 1, "Thin card", "84 top, 20 bottom, 77 tall", "Glue tabs top and bottom", "All"),
 ("T2", "Funnel front face", 1, "Thin card", "84 top, 20 bottom, 60 tall", "Glue tabs top and bottom", "All"),
 ("T3", "Funnel right face", 1, "Thin card", "69 top, 20 bottom, 68 tall", "Glue tabs on all 4 edges", "All"),
 ("T4", "Funnel left face", 1, "Thin card", "69 top, 20 bottom, 68 tall", "Glue tabs on all 4 edges", "All"),
 ("T5", "Neck strip", 1, "Thin card", "88 × 26", "4 fold lines", "All"),
 ("T7", "Paddle", 3, "Thin card or plastic lid", "28 × 47", "Shaft hole Ø2", "All"),
 ("T6", "Drop tube strip", 1, "Thin card", "88 × 23", "4 fold lines", "2 only"),
 ("T8–T11", "Side chute faces", 4, "Thin card", "about 38 × 50 each", "Glue tabs", "3 only"),
 ("T12–T14", "Dose reducers", 3, "Thin card", "20 × 20", "Holes Ø6, Ø8, Ø10", "Optional"),
]

def cut_table():
    rows = "".join(
        f"<tr><td class='code'>{c}</td><td>{n}</td><td class='num'>{q}</td><td>{m}</td><td class='num'>{s}</td><td>{h}</td><td>{b}</td></tr>"
        for c, n, q, m, s, h, b in CUT)
    return ("<table class='cut'><thead><tr><th>Code</th><th>Piece</th><th>Qty</th><th>Material</th><th>Size (mm)</th>"
            "<th>Holes and marks</th><th>Build</th></tr></thead><tbody>" + rows + "</tbody></table>")

def trap_table():
    rows = []
    for code, key in [("T1", "back"), ("T2", "front"), ("T3", "right"), ("T4", "left")]:
        pts = bt.unfold(bt.funnel[key])
        a, b, c, d = [(round(x), round(y)) for x, y in pts]
        rows.append(f"<tr><td class='code'>{code}</td><td class='num'>{a}</td><td class='num'>{b}</td>"
                    f"<td class='num'>{d}</td><td class='num'>{c}</td></tr>")
    return ("<table class='cut'><thead><tr><th>Piece</th><th>Top-left A</th><th>Top-right B</th><th>Bottom-left D</th><th>Bottom-right C</th></tr></thead>"
            "<tbody>" + "".join(rows).replace("(", "").replace(")", "") + "</tbody></table>")

# ------------------------------------------------------------------ pages
CSS = """
@page { size: A4; margin: 14mm 14mm 16mm 14mm;
  @bottom-center { content: counter(page); font: 9pt 'DejaVu Sans', sans-serif; color: #777 } }
@page tpl { margin: 0 }
* { box-sizing: border-box }
body { font: 10.5pt/1.45 'DejaVu Sans', Arial, sans-serif; color: #1b2530; margin: 0 }
h1 { font-size: 26pt; margin: 0 0 4mm; line-height: 1.1 }
h2 { font-size: 16pt; margin: 0 0 3mm; padding-bottom: 1.5mm; border-bottom: 1.2pt solid #c49a6c; break-after: avoid }
h3 { font-size: 12pt; margin: 5mm 0 1.5mm; break-after: avoid }
p { margin: 0 0 2.5mm } .muted { color: #5d6874 }
.sec { break-before: page }
.cover img { width: 100%; border-radius: 3mm; margin: 4mm 0 }
.eyebrow { font-size: 9pt; letter-spacing: .08em; text-transform: uppercase; color: #1f6f8b; margin-bottom: 2mm }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm 6mm }
.box { border: 0.8pt solid #ddd6cb; border-radius: 2mm; padding: 3mm 4mm; background: #faf7f2; break-inside: avoid }
.warn { border-left: 3pt solid #e0702a; background: #fdf1e8; padding: 2.5mm 4mm; margin: 3mm 0; break-inside: avoid }
.note { border-left: 3pt solid #1f6f8b; background: #e9f4f7; padding: 2.5mm 4mm; margin: 3mm 0; break-inside: avoid }
table.cut { width: 100%; border-collapse: collapse; font-size: 8.6pt; margin: 2mm 0 3mm }
table.cut th { text-align: left; background: #1b2530; color: #fff; padding: 1.5mm 2mm; font-weight: bold }
table.cut td { border-bottom: 0.5pt solid #ddd6cb; padding: 0.9mm 1.6mm; vertical-align: top }
td.code { font-weight: bold; white-space: nowrap } td.num { white-space: nowrap } table.cut td:nth-child(2) { white-space: nowrap }
ul.tick { list-style: none; padding: 0; margin: 0 0 2mm } ul.tick li { padding-left: 6mm; position: relative; margin: 0.8mm 0 }
ul.tick li::before { content: ""; position: absolute; left: 0; top: 1mm; width: 3.2mm; height: 3.2mm; border: 0.9pt solid #1b2530; border-radius: 0.6mm }
ol.s { margin: 0; padding-left: 6mm } ol.s li { margin: 1mm 0 }
figure { margin: 0; break-inside: avoid } figure img { width: 100%; border-radius: 2mm; display: block }
figcaption { font-size: 8.5pt; color: #5d6874; margin-top: 1mm }
.piece { display: grid; grid-template-columns: 66mm 1fr; gap: 5mm; align-items: start; border-top: 0.6pt solid #ddd6cb; padding: 3mm 0; break-inside: avoid }
.piece h3 { margin-top: 0 }
svg.pd { display: block; max-width: 66mm; height: auto }
svg.pd .cut { stroke: #111; stroke-width: 0.5 } svg.pd .fold { stroke: #1f5fbf; stroke-width: 0.5; stroke-dasharray: 3 1.5 }
svg.pd .guide { stroke: #b44; stroke-width: 0.4; stroke-dasharray: 1 1; fill: none } svg.pd text { font-family: 'DejaVu Sans', sans-serif }
svg.pd .d { stroke: #c0392b; stroke-width: 0.35 } svg.pd .dt { font-size: 4.5px; fill: #c0392b; text-anchor: middle }
svg.pd .d2 { stroke: #1f6f8b; stroke-width: 0.35 } svg.pd .dt2 { font-size: 3.6px; fill: #1f6f8b }
.step { display: grid; grid-template-columns: 82mm 1fr; gap: 6mm; align-items: start; margin: 0 0 5mm; break-inside: avoid }
.step .num { font-size: 22pt; font-weight: bold; color: #c49a6c; line-height: 1 }
.tpl { page: tpl; break-before: page; width: 210mm; height: 297mm; overflow: hidden }
.tpl img { width: 210mm; height: 297mm; display: block }
.count { display: grid; grid-template-columns: repeat(3, 1fr); gap: 3mm; margin: 3mm 0 }
.count div { border: 0.8pt solid #ddd6cb; border-radius: 2mm; padding: 2.5mm 3mm; text-align: center }
.count b { display: block; font-size: 20pt; line-height: 1.1 }
"""

def build_html():
    H = []
    # ---------------- cover
    H.append(f"""<section class="cover">
<div class="eyebrow">ESP32 fish feeder · cardboard prototype</div>
<h1>Cardboard build manual</h1>
<p class="muted">How to cut every piece from cardboard boxes and put the feeder together, step by step. It works with the firmware as it is: servo on GPIO 18, 0° closed, 90° open for 0.7 s.</p>
<img src="img/step_09_mounted.jpg" alt="Finished feeder clamped on the back glass of a tank">
<div class="count">
 <div><b>15</b>corrugated pieces</div><div><b>8</b>thin-card pieces</div><div><b>2–3 h</b>to build</div>
</div>
<p class="muted">Counts are for the open-top tank build (option 1). The lid builds swap a few pieces; the cut list shows which.</p>
<h3>What is in this manual</h3>
<ol class="s">
 <li>Tools and materials</li><li>Cut list: every piece, how many, what size</li><li>How to cut cardboard cleanly</li>
 <li>Piece by piece: how to mark and cut each one</li><li>Assembly, step by step with pictures</li>
 <li>Mounting on the tank</li><li>Test and tune</li><li>1:1 templates to print and cut around (last 6 pages)</li>
</ol>
</section>""")
    # ---------------- tools
    H.append("""<section class="sec"><h2>1 · Tools and materials</h2>
<div class="grid2"><div class="box"><h3 style="margin-top:0">Materials</h3>""" + tick([
        "2–3 corrugated delivery boxes (single wall, about 3 mm thick)",
        "1 cereal or biscuit box (thin card, about 0.5–1 mm)",
        "SG90 servo with its horns and the tiny screws",
        "ESP32 board, USB cable, 3 jumper wires",
        "Optional: 470 µF capacitor (stops resets when the servo moves)",
        "Felt pads or foam tape (protects the glass)",
        "Masking tape",
        "Optional: a plastic takeaway lid for a stiffer paddle",
    ]) + """</div><div class="box"><h3 style="margin-top:0">Tools</h3>""" + tick([
        "Sharp craft knife (snap-off blade) and spare blades",
        "Steel ruler, 30 cm (not plastic: the knife cuts into it)",
        "Cutting mat or an old chopping board",
        "Set square or any 90° corner (a book works)",
        "Pencil and eraser",
        "Empty ballpoint pen for scoring fold lines",
        "Hot glue gun and sticks (or PVA wood glue and clothes pegs)",
        "Glue stick (to stick printed templates onto cardboard)",
    ]) + """</div></div>
<div class="warn"><b>Safety.</b> Always cut away from your hand and keep fingers behind the ruler. Snap off a fresh blade segment when cuts start tearing. Hot glue burns: keep a cup of water nearby.</div>
<h3>Two ways to mark the pieces</h3>
<div class="grid2">
 <div class="box"><b>A. Print the templates (easiest).</b> Print the last 6 pages of this PDF at <b>100 % / Actual size</b>, never "Fit to page". Measure the black bar at the bottom of each template page: it must be exactly 50 mm. Glue-stick the pages onto the cardboard and cut through paper and cardboard together.</div>
 <div class="box"><b>B. Measure and draw.</b> No printer? Every piece is given with its sizes in sections 2 and 4. Draw rectangles with the ruler and set square. Only the funnel faces and the paddle are not rectangles; their corner points are listed in section 4.</div>
</div></section>""")
    # ---------------- cut list
    H.append("<section class='sec'><h2>2 · Cut list</h2><p>All sizes are width × height in millimetres. "
             "\"Build\" says which mount needs the piece: <b>1</b> open-top tank (rim clamp), <b>2</b> sitting on a lid, <b>3</b> lid you can't cut (side chute).</p>"
             + cut_table() +
             """<div class="note"><b>Before you cut:</b> write each code (C1, C2…) on its piece in pencil as soon as it is cut. Many pieces look alike.</div>
<h3>How many pieces for each build</h3>
<table class="cut"><thead><tr><th>Build</th><th>Corrugated</th><th>Thin card</th><th>Also needs</th></tr></thead><tbody>
<tr><td>1 · Open-top tank</td><td>C1–C11 (15 pieces)</td><td>T1–T5, T7 ×3 (8 pieces)</td><td>Felt pads</td></tr>
<tr><td>2 · Sitting on a lid</td><td>C1–C6, C9–C12 (12 pieces)</td><td>T1–T7 (9 pieces)</td><td>4 rubber or felt feet, Velcro</td></tr>
<tr><td>3 · Side chute</td><td>C1–C11 (15 pieces)</td><td>T1–T5, T7 ×3, T8–T11 (12 pieces)</td><td>Felt pads</td></tr>
</tbody></table></section>""")
    # ---------------- how to cut
    H.append("""<section class="sec"><h2>3 · How to cut cardboard cleanly</h2>
<div class="grid2"><div>
<h3>Flatten and plan</h3><ol class="s">
<li>Open the boxes flat. Use the big flat panels; avoid creases, tape and printed flaps.</li>
<li>Look at the edge of the cardboard: you will see the wavy "flutes". For the four <b>tower walls (C2, C3, C4)</b> lay the pieces so the flutes run <b>up and down</b>. The walls are much stiffer that way.</li>
<li>Lay out all pieces before cutting anything, so they fit on your boxes.</li></ol>
<h3>Mark</h3><ol class="s">
<li>Draw with a sharp pencil. Start from a straight factory edge of the box when you can; it saves one cut.</li>
<li>Use the set square for every corner. A piece that is not square makes the tower lean.</li>
<li>Draw holes and fold lines too, and write the code on the piece.</li></ol>
</div><div>
<h3>Cut</h3><ol class="s">
<li>Hold the steel ruler on the side of the line that is the <b>piece</b>, so if the knife slips it cuts into waste.</li>
<li>Make <b>3 light passes</b> instead of one hard one: first pass through the top paper, second through the flutes, third through the bottom paper.</li>
<li>For holes and windows, cut the corners first by pushing the knife tip straight down, then cut the straight lines between them.</li>
<li>Thin card cuts in one or two passes. Scissors are fine for the funnel faces and tabs.</li></ol>
<h3>Fold</h3><ol class="s">
<li>Press hard along the dashed fold line with an empty ballpoint pen and the ruler (this is "scoring").</li>
<li>Fold <b>away</b> from the scored side for thin card, so the score ends up on the outside corner.</li>
<li>For the corrugated clamp C7, cut halfway through on the <b>inside</b> of each fold (one light pass only), then bend.</li></ol>
</div></div>
<div class="note"><b>Accuracy:</b> try to stay within 1 mm. The only places where it really matters are the servo slot (the servo must fit snugly) and the 11 mm gap in the clamp.</div>
</section>""")
    # ---------------- piece by piece
    pieces = [
     ("C1", "Floor plate", "Corrugated, cut 1", [
        "Rectangle <b>90 × 115</b>. Mark one short side as the FRONT edge (it will face the water).",
        "Drop hole <b>28 wide × 22 deep</b>: starts 31 mm from the left edge and 3 mm from the front edge. Cut it out.",
        "Pencil lines across the piece at <b>30 mm</b> from the front (inner face of the glass) and <b>75 mm</b> from the front (where the back wall stands).",
        "Clamp rectangle 60 × 17: 15 mm from the left, 27 mm from the front. This is where the clamp glues underneath."],
        [(31, 3, 59, 3, "28"), (31, 0, 31, 3, "3"), (0, 75, 90, 75, "75 from front")]),
     ("C2", "Tower front wall", "Corrugated, cut 1", [
        "Rectangle <b>90 wide × 143 tall</b>, flutes running up and down.", "Nothing to cut out."], []),
     ("C3", "Tower back wall", "Corrugated, cut 1", [
        "Rectangle <b>90 × 143</b>, flutes up and down.",
        "Window <b>60 wide × 62 tall</b>: 15 mm in from each side, its bottom edge 5 mm above the bottom of the wall. Cut it out; it is the access door for the servo and wires."],
        [(15, 138, 75, 138, "60"), (78, 76, 78, 138, "62")]),
     ("C4", "Tower side walls", "Corrugated, cut 2", [
        "Two rectangles <b>69 wide × 143 tall</b>, flutes up and down.",
        "On each, draw a line <b>30 mm</b> up from the bottom (\"shelf underside\") and one <b>103 mm</b> up (\"funnel top edge\")."],
        [(72, 113, 72, 143, "30"), ]),
     ("C5", "Servo shelf", "Corrugated, cut 1", [
        "Rectangle <b>84 × 69</b>. Mark one long side as FRONT.",
        "Neck notch <b>21 × 21</b>, centred on the front edge (31.5 mm from each side). Because it almost touches the front edge, cut it as a notch open to the front.",
        "Servo slot <b>12.6 × 23.2</b> (long side front to back): 35.7 mm from the left edge, 30 mm back from the front edge. Measure your servo body first and cut the slot just big enough that it slides in snugly."],
        [(31.5, 24, 52.5, 24, "21"), (35.7, 56, 48.3, 56, "12.6")]),
     ("C6", "Shelf support strips", "Corrugated, cut 2", ["Two strips <b>69 × 8</b>."], []),
     ("C7", "Rim clamp", "Corrugated, cut 1", [
        "Rectangle <b>60 wide × 87 long</b>.",
        "Fold lines across it at <b>45 mm</b> and <b>62 mm</b> from one end. That makes a 45 mm outer leg, a 17 mm top and a 25 mm inner leg.",
        "Half-cut on the inside of both folds, then bend into an upside-down U. The gap between the legs should be about 11 mm."],
        [(63, 0, 63, 45, "45"), (63, 45, 63, 62, "17"), (63, 62, 63, 87, "25")]),
     ("C8", "Shims", "Corrugated, cut 3", ["Three rectangles <b>60 × 25</b>. You will use 1 to 3 of them depending on your glass."], []),
     ("C9", "Hopper lid top + C10 plug", "Corrugated, cut 1 of each", [
        "C9: rectangle <b>90 × 75</b>. C10: rectangle <b>83 × 68</b>.",
        "Glue C10 centred under C9. The plug drops into the top of the tower and stops the lid sliding off."], []),
     ("C11", "ESP32 bay cover", "Corrugated, cut 1", [
        "Draw a <b>170 × 27</b> strip (the bottom band). On its top edge, in the middle, add a <b>90 × 40</b> rectangle (40 mm in from each end). Cut around the whole T shape.",
        "Fold lines: along the join between the 90 × 40 top and the strip, and straight down at 40 mm and 130 mm across the strip.",
        "USB notch <b>12 × 8</b> in the middle of the bottom edge."], []),
     ("T1", "Funnel faces T1–T4", "Thin card, cut 1 of each", [
        "These are trapezoids. Easiest: cut them from the printed template (template page 5).",
        "To draw them by hand, mark the 4 corners from the table below (x across, y down, in mm from the top-left corner A), join them, then add a <b>7 mm glue tab</b> on the edges listed in the cut list.",
        trap_table()], []),
     ("T5", "Neck strip", "Thin card, cut 1", [
        "Strip <b>88 × 26</b>. Fold lines at <b>20, 40, 60 and 80 mm</b>. The last 8 mm is the glue tab.",
        "Folded, it makes a 20 mm square tube."], []),
     ("T7", "Paddle", "Thin card ×3 (or 1 from a plastic lid)", [
        "Drop shape <b>28 wide × 47 long</b>: a small circle Ø16 and a big circle Ø28 whose centres are 25 mm apart, joined by straight lines.",
        "Mark the small circle's centre: that is the servo shaft. Poke a 2 mm hole there for the horn screw.",
        "Cut 3 and glue them into one stack so it doesn't bend. A piece of plastic lid works even better."], []),
    ]
    H.append("<section class='sec'><h2>4 · Piece by piece</h2><p class='muted'>Red numbers are the overall size, blue numbers point out a hole or line. Grey/blue dashed lines are folds, red dotted lines are pencil guides (don't cut them).</p>")
    for code, name, sub, steps, extra in pieces:
        H.append(f"<div class='piece'><div>{part_svg(code, extra_dims=extra)}</div><div><h3>{code} · {name}</h3><p class='muted'>{sub}</p><ol class='s'>"
                 + "".join(f"<li>{s}</li>" if not s.startswith("<table") else f"</ol>{s}<ol class='s'>" for s in steps) + "</ol></div></div>")
    H.append("<div class='note'><b>Lid builds only:</b> C12 is the same as the floor plate (90 × 115) with a 20 × 20 hole 35 mm from the left and 4 mm from the front. T6 is like the neck strip but 23 mm tall. For the side chute (T8–T11) use the template on page 6; they are small and easier to cut than to measure.</div></section>")
    # ---------------- assembly
    steps = [
     ("step_01_floor", "Prepare the floor", [
        "Lay C1 on the table, FRONT edge towards you.",
        "Check the pencil lines are on top: the 30 mm line, the 75 mm line and the clamp rectangle.",
        "Do step 0 first if you have not: <b>power the servo once</b> so it moves to 0° (the firmware does this at boot). Then unplug it and don't turn the shaft by hand."]),
     ("step_02_front_back", "Glue the front and back walls", [
        "Run hot glue along the bottom edge of the front wall C2 and stand it on the floor, flush with the FRONT edge.",
        "Glue the back wall C3 standing on the 75 mm line, window at the bottom.",
        "Hold each one square for 30 seconds until the glue sets. Use a book as a square."]),
     ("step_03_sides_supports", "Add the side walls and shelf supports", [
        "Glue the two side walls C4 between the front and back walls, sitting on the floor. The pencil lines face inwards.",
        "Glue a support strip C6 inside each side wall, its top edge exactly on the 30 mm \"shelf underside\" line.",
        "Check from above that the tower is a rectangle and not a diamond."]),
     ("step_04_shelf_servo", "Build the gate on the shelf (outside the tower)", [
        "Push the servo <b>shaft down</b> through the slot in the shelf C5 until the mounting tabs rest on top. The shaft end goes towards the neck notch. Glue or screw the tabs.",
        "Glue the 3 paddle layers together. Hot-glue the servo horn onto the paddle at the shaft mark, with the horn arm pointing away from the round end.",
        "Press the horn onto the shaft so the round end points at the neck notch. That is <b>closed</b>. Add the horn screw.",
        "Fold the neck strip T5 into a square tube and glue its tab. Push it down through the notch until its bottom is about <b>1 mm above the paddle</b> (use a folded sheet of paper as a spacer). Glue it to the shelf.",
        "Turn the horn gently by hand to 90° and back: the paddle must swing under the neck without rubbing."]),
     ("step_05_shelf_in_tower", "Drop the shelf into the tower", [
        "Feed the servo cable out through the back window first.",
        "Lower the shelf from the top until it sits on the two support strips. The neck is at the front, against the front wall.",
        "Glue the shelf to the supports and walls. In the picture the side and front walls are see-through so you can see inside."]),
     ("step_06_funnel", "Make and fit the funnel", [
        "Fold all glue tabs on T1–T4. Glue the side tabs of T3 and T4 under the edges of T1 (back) and T2 (front) to make a funnel.",
        "Run masking tape along the inside seams so flakes can't catch.",
        "Lower it into the tower. The bottom tabs wrap around the top of the neck; the top tabs glue to the walls along the \"funnel top edge\" line (103 mm).",
        "Pour in a spoon of food and check it slides down to the paddle."]),
     ("step_07_complete", "Electronics bay and lid", [
        "Put the ESP32 on the floor behind the tower on a little foam. Wire the servo: <b>brown → GND, red → 5V (VIN), orange → GPIO 18</b>. Add the 470 µF capacitor across 5V and GND if you have one.",
        "Fold the bay cover C11 into a box with one open side, put it over the ESP32 with the open side against the tower, USB cable out of the notch. Tape the corners.",
        "Glue the plug C10 under the lid C9 and put it on top of the tower."]),
     ("step_08_clamp", "Fit the rim clamp (open-top tank)", [
        "Fold C7 into an upside-down U.",
        "Glue the 17 mm top of the U under the floor, on the clamp rectangle. The <b>short 25 mm leg goes towards the front</b> (that leg goes inside the tank).",
        "Stick felt or foam tape on the inside faces of both legs."]),
    ]
    H.append("<section class='sec'><h2>5 · Assembly, step by step</h2>")
    for i, (im, title, items) in enumerate(steps, 1):
        H.append(f"<div class='step'>{img(im)}<div><div class='num'>{i}</div><h3 style='margin-top:1mm'>{title}</h3><ol class='s'>"
                 + "".join(f"<li>{x}</li>" for x in items) + "</ol></div></div>")
    H.append("</section>")
    # ---------------- mounting
    H.append("""<section class="sec"><h2>6 · Mounting on the tank</h2>
<div class="step">""" + img("step_09_mounted", "Option 1: clamped on the back glass") + """<div><h3 style="margin-top:0">Option 1 · Open-top tank</h3><ol class="s">
<li>Hang the clamp on the back (or side) glass with the feeder body outside the tank.</li>
<li>Push the feeder towards the water until the glass touches the <b>inner</b> leg.</li>
<li>Slide shims C8 into the gap between the glass and the <b>outer</b> leg until it is snug (table below).</li>
<li>Check the feeder stands straight. Only about 30 mm reaches over the water.</li></ol>
<table class="cut"><thead><tr><th>Glass</th><th>Gap</th><th>Shims</th></tr></thead><tbody>
<tr><td>4 mm</td><td>7 mm</td><td>2 shims + 1 layer thin card</td></tr><tr><td>5 mm</td><td>6 mm</td><td>2 shims</td></tr>
<tr><td>6 mm</td><td>5 mm</td><td>1 shim + 2 layers thin card</td></tr><tr><td>8 mm</td><td>3 mm</td><td>1 shim</td></tr>
<tr><td>10 mm</td><td>1 mm</td><td>felt or foam tape only</td></tr></tbody></table>
<p class="muted">For extra grip in cardboard, add two binder clips on the outer leg.</p></div></div>
<div class="step">""" + img("step_09b_lid", "Option 2: standing on the lid") + """<div><h3 style="margin-top:0">Option 2 · Tank with a lid</h3><ol class="s">
<li>Skip the clamp. Use the lid's feeding flap, or cut a <b>32 mm hole</b> in a plastic lid. Never cut a glass lid.</li>
<li>Fold the drop tube T6 into a square tube and glue it into the hole of the adapter plate C12, sticking out 15 mm underneath.</li>
<li>Glue 4 rubber or felt feet in the corners, then glue the feeder floor on top so the drop hole sits over the tube.</li>
<li>Stand it on the lid with the tube in the hole. Velcro lets you lift it off to open the lid. Keep it away from hot lights.</li></ol>
<h3>Option 3 · Lid you can't cut</h3><ol class="s">
<li>Build the clamp as in option 1.</li>
<li>Glue the chute pieces T8–T11 into a slim chute and glue its top tabs under the floor around the drop hole, right against the clamp's inner leg.</li>
<li>Hang it in the cable gap at the back of the tank. The gap between the glass and the lid must be at least 14 mm.</li></ol></div></div>
</section>""")
    # ---------------- test
    H.append("""<section class="sec"><h2>7 · Test and tune</h2>
<div class="grid2"><div><h3 style="margin-top:0">First test (over a cup, not the tank)</h3><ol class="s">
<li>Put 2 tablespoons of food in the hopper.</li><li>Hold a cup under the drop hole.</li>
<li>Press <b>FEED</b> on the dashboard 10 times, waiting 5 seconds between presses (the firmware cooldown).</li>
<li>Count or weigh what came out and divide by 10. That is one portion.</li></ol>
<h3>Too much food per feed?</h3><p>Drop a dose reducer down the funnel so it rests on top of the neck: T12 (Ø6) for small pellets, T13 (Ø8) for medium, T14 (Ø10) for flakes. Lift it out with tweezers to change it.</p></div>
<div><h3 style="margin-top:0">If something is wrong</h3>
<table class="cut"><tbody>
<tr><td><b>No food comes out</b></td><td>Flakes are jamming. Use the bigger reducer or none, and tap the hopper. Pellets flow better than flakes.</td></tr>
<tr><td><b>Servo buzzes or paddle rubs</b></td><td>Raise the neck a little. Check nothing touches the paddle at 90°.</td></tr>
<tr><td><b>ESP32 restarts when feeding</b></td><td>Add the 470 µF capacitor, or power the servo from a separate 5 V supply with GND shared.</td></tr>
<tr><td><b>Feeder leans</b></td><td>Add a shim. Push the heavy back end so it sits over the outer leg.</td></tr>
<tr><td><b>Cardboard going soft</b></td><td>Humidity. Cardboard is for testing the shapes; for daily use, print the parts in PETG from the STL files.</td></tr>
</tbody></table></div></div>
<div class="note"><b>Next:</b> once the cardboard version works, the same parts are in <i>hardware/stl/</i> for 3D printing, and <i>hardware/cad/feeder.scad</i> lets you change any size.</div>
<h3>Appendix: 1:1 templates</h3><p>The next 6 pages are the cut templates. Print just those pages at <b>100 % / Actual size</b> and check the 50 mm bar before cutting. Pages 1–4 are corrugated pieces, pages 5–6 are thin card.</p>
</section>""")
    # ---------------- templates
    tdir = os.path.join(HW, "templates")
    for f in sorted(x for x in os.listdir(tdir) if x.startswith("page_") and x.endswith(".svg")):
        H.append(f"<div class='tpl'><img src='../templates/{f}'></div>")
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Feeder cardboard build manual</title><style>{CSS}</style></head><body>{''.join(H)}</body></html>"

if __name__ == "__main__":
    src = os.path.join(MAN, "manual.html"); open(src, "w").write(build_html())
    out = os.path.join(MAN, "feeder_cardboard_build_manual.pdf")
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{src}');await p.waitForTimeout(500);
await p.pdf({{path:{json.dumps(out)},format:'A4',preferCSSPageSize:true,printBackground:true}});await b.close();}})();"""
    subprocess.run(["node", "-e", js], check=True)
    print("wrote", out)
