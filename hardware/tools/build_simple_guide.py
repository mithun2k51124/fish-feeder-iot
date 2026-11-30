#!/usr/bin/env python3
"""Short picture-first cardboard build guide (A4 landscape PDF, sizes in cm).

Run:  python3 hardware/tools/build_simple_guide.py
Needs: hardware/manual/simple_img/*.jpg (step renders + video frames),
build_templates.py, and Playwright with Chromium (Node).
"""
import os, re, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_templates as bt
import cutpages

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(HW, "manual")
P = {p.code: p for p in bt.parts}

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
    H.extend(cutpages.pages())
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
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}{cutpages.CSS}</style></head><body>{''.join(H)}</body></html>"

if __name__ == "__main__":
    src = os.path.join(MAN, "simple_guide.html"); open(src, "w").write(build())
    out = os.path.join(MAN, "feeder_simple_picture_guide.pdf")
    js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();"
          f"await p.goto('file://{src}');await p.waitForTimeout(500);"
          f"await p.pdf({{path:{json.dumps(out)},preferCSSPageSize:true,printBackground:true}});await b.close();}})();")
    subprocess.run(["node", "-e", js], check=True)
    print("wrote", out)
