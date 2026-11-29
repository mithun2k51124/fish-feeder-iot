#!/usr/bin/env python3
"""Bundle the GLB models and drawings into one self-contained viewer page.

Run:  python3 hardware/tools/build_viewer.py
Writes hardware/viewer/index.html (open it in any modern browser; it loads
three.js from a CDN, so it needs internet the first time).
"""
import os, base64, sys
HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b64 = lambda p: base64.b64encode(open(os.path.join(HW, p), "rb").read()).decode()
html = open(os.path.join(HW, "tools", "viewer_template.html")).read()
for k in ["open_top", "lid_top", "side_chute"]:
    html = html.replace(f"__GLB_{k}__", b64(f"model/feeder_{k}.glb"))
html = html.replace("__SHEET1__", "data:image/svg+xml;base64," + b64("drawings/sheet1_core_open_top.svg"))
html = html.replace("__SHEET2__", "data:image/svg+xml;base64," + b64("drawings/sheet2_mounting_options.svg"))
html = html.replace("__TPL__", "data:image/svg+xml;base64," + b64("templates/page_05.svg"))
os.makedirs(os.path.join(HW, "viewer"), exist_ok=True)
full = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<style>body{margin:0}img{max-width:100%}</style>\n</head>\n<body>\n' + html + '\n</body>\n</html>\n')
open(os.path.join(HW, "viewer", "index.html"), "w").write(full)
if len(sys.argv) > 1:            # optional: also write the bare fragment (used for the hosted page)
    open(sys.argv[1], "w").write(html)
print("wrote viewer/index.html", len(full) // 1024, "KB")
