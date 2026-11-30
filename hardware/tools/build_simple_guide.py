#!/usr/bin/env python3
"""Short picture-first cardboard build guide (A4 landscape PDF, sizes in cm).

Run:  python3 hardware/tools/build_simple_guide.py
Needs: hardware/manual/simple_img/*.jpg (step renders + video frames),
build_templates.py, and Playwright with Chromium (Node).
"""
import os, re, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_templates as bt

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(HW, "manual")
P = {p.code: p for p in bt.parts}
SCALE = 0.5   # drawings on the cut pages are half size

def piece(code, title, qty, size, note="", color="#e9c9a0"):
    """One cut-list tile: half-size drawing + big cm label."""
    p = P[code]
    body = "".join(e for e in p.el if not e.startswith("<text"))
    body = body.replace('fill="#fff"', 'fill="#ffffff"')
    pad = 2
    w, h = p.w + 2*pad, p.h + 2*pad
    svg = (f'<svg viewBox="{-pad} {-pad} {w} {h}" style="width:{w*SCALE:.1f}mm;height:{h*SCALE:.1f}mm">' +
           (f'<rect x="0" y="0" width="{p.w}" height="{p.h}" fill="{color}" opacity="0.55"/>' if code.startswith("C") and code != "C11" else "") + f'{body}</svg>')
    q = f'<span class="qty">×{qty}</span>' if qty > 1 else ""
    return (f'<div class="tile"><div class="draw">{svg}</div><div class="lab"><b>{title}</b>{q}'
            f'<div class="size">{size}</div>' + (f'<div class="note">{note}</div>' if note else "") + '</div></div>')

CSS = """
@page { size: A4 landscape; margin: 10mm 12mm }
* { box-sizing: border-box }
body { margin: 0; font: 13pt/1.35 'DejaVu Sans', Arial, sans-serif; color: #1b2530 }
.page { break-after: page; height: 188mm; display: flex; flex-direction: column; gap: 4mm; overflow: hidden }
.page:last-child { break-after: auto }
h1 { font-size: 30pt; margin: 0; line-height: 1.1 } h2 { font-size: 20pt; margin: 0 }
.sub { color: #5d6874; font-size: 12pt }
.hero { flex: 1; min-height: 0; display: grid; grid-template-columns: 1.6fr 1fr; gap: 8mm; align-items: center }
.hero img { width: 100%; border-radius: 3mm }
.need { font-size: 12pt } .need li { margin: 1.5mm 0 }
.three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5mm; flex: 1 }
.three figure { margin: 0 } .three img { width: 100%; border-radius: 2mm }
.three figcaption { font-size: 13pt; margin-top: 2mm } .three b.n { color: #ff7a1a; font-size: 18pt; margin-right: 2mm }
.tiles { display: flex; flex-wrap: wrap; gap: 5mm 9mm; align-items: flex-start; align-content: flex-start; flex: 1 }
.tile { display: flex; gap: 3mm; align-items: flex-start }
.tile .lab b { display: block; font-size: 12pt } .tile .size { font-size: 15pt; font-weight: bold; color: #c0392b; white-space: nowrap }
.tile .note { font-size: 9.5pt; color: #5d6874; max-width: 52mm } .qty { background: #1b2530; color: #fff; font-size: 11pt; padding: 0 2mm; border-radius: 2mm; margin-left: 1mm }
.key { font-size: 10pt; color: #5d6874 } .key i { display: inline-block; width: 7mm; height: 0; vertical-align: middle; margin: 0 1.5mm 0 4mm }
.steps { display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; flex: 1; min-height: 0 }
.step { display: flex; flex-direction: column; gap: 2mm; min-height: 0 }
.step .pic { position: relative; flex: 1; min-height: 0; background: #f4f6f7; border-radius: 3mm; overflow: hidden; display: flex; align-items: center; justify-content: center }
.step .pic img { max-width: 100%; max-height: 100%; display: block }
.step .num { position: absolute; left: 3mm; top: 2mm; font-size: 30pt; font-weight: bold; color: #1b2530 }
.step p { margin: 0; font-size: 14pt } .step p b { color: #c0392b }
.wire { position: absolute; right: 3mm; bottom: 3mm; background: #fff; border-radius: 2mm; padding: 2mm 3mm; font-size: 11pt; box-shadow: 0 0.5mm 2mm rgba(0,0,0,.15) }
.wire span { display: inline-block; width: 9mm; height: 2mm; border-radius: 1mm; vertical-align: middle; margin-right: 2mm }
.tile svg .cut { stroke: #111; stroke-width: 0.8 } .tile svg .fold { stroke: #1f5fbf; stroke-width: 0.8; stroke-dasharray: 3 2 } .tile svg .guide { stroke: #c0392b; stroke-width: 0.6; stroke-dasharray: 1.5 1.5; fill: none } .tile svg line.cut { stroke-width: 0.8 }
.tip { background: #fff4e8; border-left: 2mm solid #ff7a1a; padding: 3mm 4mm; font-size: 12pt; border-radius: 0 2mm 2mm 0 }
"""

def step(n, img, text, extra=""):
    return (f'<div class="step"><div class="pic"><img src="simple_img/{img}.jpg"><div class="num">{n}</div>{extra}</div>'
            f'<p>{text}</p></div>')

def build():
    H = []
    # 1. cover
    H.append("""<div class="page"><div><h1>Build the fish feeder from cardboard</h1>
<div class="sub">Easy picture guide · all sizes in cm · about 2 hours</div></div>
<div class="hero"><img src="simple_img/video_7.jpg"><div>
<h2 style="font-size:16pt">You need</h2><ul class="need">
<li>2 cardboard boxes (delivery boxes)</li><li>1 cereal box (thin card)</li>
<li>Cutter knife, metal ruler, pencil</li><li>Hot glue gun</li><li>SG90 servo + ESP32 (you have these)</li><li>Some felt or foam tape</li></ul>
<div class="tip">In the build pictures, the <b>orange</b> part is the one you add in that step.</div></div></div></div>""")
    # 2. how it works
    H.append("""<div class="page"><h2>How it works</h2><div class="three">
<figure><img src="simple_img/video_14.jpg"><figcaption><b class="n">1</b>Food waits in a funnel, held up by a small paddle.</figcaption></figure>
<figure><img src="simple_img/video_31.jpg"><figcaption><b class="n">2</b>Press FEED: the servo turns and the paddle swings away.</figcaption></figure>
<figure><img src="simple_img/video_35.jpg"><figcaption><b class="n">3</b>Food drops into the water. The paddle closes again.</figcaption></figure>
</div></div>""")
    key = ('<div class="key">Drawings are half size. Cut on the solid line<i style="border-top:0.5mm solid #111"></i>'
           ' fold on the dashed line<i style="border-top:0.5mm dashed #1f5fbf"></i> white box = cut it out.'
           ' Real-size templates to trace: cardboard_templates_A4.pdf</div>')
    # 3. cut: walls
    H.append('<div class="page"><h2>Cut 1 · From the cardboard box (big pieces)</h2>' + key + '<div class="tiles">'
             + piece("C1", "Floor", 1, "9 × 11.5 cm", "Hole 2.8 × 2.2 cm, 0.3 cm from the front edge, in the middle")
             + piece("C2", "Front wall", 1, "9 × 14.3 cm")
             + piece("C3", "Back wall", 1, "9 × 14.3 cm", "Window 6 × 6.2 cm, 0.5 cm up from the bottom")
             + piece("C4", "Side wall", 2, "6.9 × 14.3 cm", "Pencil line 3 cm up from the bottom")
             + '</div></div>')
    # 4. cut: small corrugated
    H.append('<div class="page"><h2>Cut 2 · From the cardboard box (small pieces)</h2>' + key + '<div class="tiles">'
             + piece("C5", "Servo shelf", 1, "8.4 × 6.9 cm", "Notch 2.1 × 2.1 cm at the front. Servo slot 1.3 × 2.3 cm, 3 cm from the front (check it fits your servo)")
             + piece("C7", "Clamp", 1, "6 × 8.7 cm", "Fold at 4.5 cm and 6.2 cm")
             + piece("C9", "Lid", 1, "9 × 7.5 cm")
             + piece("C10", "Lid plug", 1, "8.3 × 6.8 cm")
             + piece("C11", "Electronics cover", 1, "17 × 6.7 cm", "T shape: top part 9 × 4 cm")
             + piece("C8", "Shim", 3, "6 × 2.5 cm")
             + piece("C6", "Strip", 2, "6.9 × 0.8 cm")
             + '</div></div>')
    # 5. cut: thin card
    H.append('<div class="page"><h2>Cut 3 · From the cereal box (thin card)</h2>' + key.replace("Drawings are half size.", "Drawings are half size. The tan flaps are glue tabs.") + '<div class="tiles">'
             + piece("T1", "Funnel back", 1, "8.4 top · 2 bottom · 7.7 tall", "", "#f4e6cc")
             + piece("T2", "Funnel front", 1, "8.4 top · 2 bottom · 6 tall", "", "#f4e6cc")
             + piece("T3", "Funnel right", 1, "6.9 top · 2 bottom · 6.8 tall", "", "#f4e6cc")
             + piece("T4", "Funnel left", 1, "6.9 top · 2 bottom · 6.8 tall", "", "#f4e6cc")
             + piece("T5", "Neck strip", 1, "8.8 × 2.6 cm", "Fold every 2 cm", "#f4e6cc")
             + piece("T7", "Paddle", 3, "2.8 × 4.7 cm", "Glue the 3 together so it is stiff", "#f4e6cc")
             + '</div><div class="key">The funnel pieces are easiest to trace from the real-size template (page 5 of cardboard_templates_A4.pdf).</div></div>')
    # build steps, 2 per page
    S = [
     ("s01_walls", "Glue the <b>front wall</b> on the front edge of the floor, and the <b>back wall</b> 7.5 cm behind it."),
     ("s02_sides", "Glue the two <b>side walls</b> between them. Now it is a tall box."),
     ("s03_strips", "Glue one <b>strip</b> inside each side wall, <b>3 cm</b> up from the floor."),
     ("s04_servo", "Power the servo once (it goes to closed). Push it <b>shaft down</b> into the shelf slot and glue."),
     ("s05_paddle", "Glue the <b>paddle</b> onto the servo arm and push it on, pointing at the notch."),
     ("s06_neck", "Fold the <b>neck</b> into a 2 cm square tube. Push it into the notch, <b>0.1 cm</b> above the paddle."),
     ("s07_shelf_in", "Drop the <b>shelf</b> into the box so it sits on the two strips. Glue it."),
     ("s08_funnel", "Glue the 4 <b>funnel</b> pieces together and drop it in, onto the neck."),
     ("s09_esp32", "Put the <b>ESP32</b> at the back, connect the servo, and cover it with the folded cover."),
     ("s10_clamp", "Fold the <b>clamp</b> into a U and glue it under the floor. Short leg to the front."),
     ("s11_lid", "Glue the plug under the <b>lid</b> and put it on top. Fill with food here."),
     ("video_55", "Hang it on the glass. Push <b>shims</b> into the outside gap until it is tight."),
    ]
    wire = ('<div class="wire"><div><span style="background:#7a4a2a"></span>brown → GND</div>'
            '<div><span style="background:#d9342b"></span>red → 5V</div>'
            '<div><span style="background:#f08a24"></span>orange → pin 18</div></div>')
    for i in range(0, len(S), 2):
        cells = ""
        for k in (i, i+1):
            img, text = S[k]
            cells += step(k+1, img, text, wire if img == "s09_esp32" else "")
        H.append(f'<div class="page"><h2>Build · steps {i+1}–{i+2}</h2><div class="steps">{cells}</div></div>')
    # test page
    H.append("""<div class="page"><h2>Test it</h2><div class="hero"><img src="simple_img/video_35.jpg"><div>
<p style="font-size:15pt;margin:0 0 4mm">Put 2 spoons of food in. Hold a cup under it and press <b>FEED</b> on your phone.</p>
<div class="tip" style="margin-bottom:4mm"><b>Too much food?</b> Drop a small card square with a 0.6–1 cm hole onto the neck.</div>
<div class="tip" style="margin-bottom:4mm"><b>No food comes out?</b> Tap the box. Flakes stick more than pellets.</div>
<div class="tip"><b>Paddle rubs?</b> Lift the neck tube a tiny bit.</div></div></div></div>""")
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(H)}</body></html>"

if __name__ == "__main__":
    src = os.path.join(MAN, "simple_guide.html"); open(src, "w").write(build())
    out = os.path.join(MAN, "feeder_simple_picture_guide.pdf")
    js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();"
          f"await p.goto('file://{src}');await p.waitForTimeout(500);"
          f"await p.pdf({{path:{json.dumps(out)},preferCSSPageSize:true,printBackground:true}});await b.close();}})();")
    subprocess.run(["node", "-e", js], check=True)
    print("wrote", out)
