#!/usr/bin/env python3
"""Export STL parts and GLB scenes from hardware/cad/feeder.scad.

Run from anywhere:  python3 hardware/tools/build_models.py
Needs: openscad, python packages trimesh + numpy.
"""
import os, subprocess, tempfile, json
import numpy as np, trimesh

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAD = os.path.join(HW, "cad", "feeder.scad")
STL_DIR = os.path.join(HW, "stl"); GLB_DIR = os.path.join(HW, "model")
os.makedirs(STL_DIR, exist_ok=True); os.makedirs(GLB_DIR, exist_ok=True)
TMP = tempfile.mkdtemp()

def scad_mesh(expr, name):
    src = os.path.join(TMP, name + ".scad"); out = os.path.join(TMP, name + ".stl")
    with open(src, "w") as f:
        f.write(f'use <{SCAD}>\n$fn=48;\n{expr};\n')
    subprocess.run(["openscad", "-o", out, src], check=True, capture_output=True)
    return trimesh.load(out, force="mesh")

# colours (RGBA 0-255)
CARD   = (196, 154, 108, 255)   # corrugated cardboard
CARD2  = (176, 132, 88, 255)
THIN   = (232, 214, 180, 255)   # thin card
GATE   = (245, 245, 240, 255)
SERVO  = (40, 110, 220, 255)
HORN   = (250, 250, 250, 255)
PCB    = (30, 30, 34, 255)
CLAMP  = (150, 104, 62, 255)
SHIM   = (214, 170, 120, 255)
ACCENT = (230, 120, 40, 255)
GLASS  = (170, 215, 235, 70)
WATER  = (60, 140, 220, 60)
LID    = (200, 220, 230, 110)

def core_parts(z):
    T = f"translate([0,0,{z}])"
    return [
        ("floor",        f"{T} floor_plate()",   CARD),
        ("tower_front",  f"{T} tower_front()",   CARD),
        ("tower_back",   f"{T} tower_back()",    CARD),
        ("tower_sides",  f"{T} tower_sides()",   CARD2),
        ("shelf",        f"{T} shelf()",         CARD2),
        ("shelf_supports", f"{T} shelf_supports()", CARD2),
        ("neck",         f"{T} neck_tube()",     THIN),
        ("funnel",       f"{T} funnel()",        THIN),
        ("hopper_lid",   f"{T} hopper_lid()",    CARD2),
        ("bay_cover",    f"{T} bay_cover()",     CARD2),
        ("servo",        f"{T} servo_sg90()",    SERVO),
        ("esp32",        f"{T} esp32_board()",   PCB),
        ("gate_horn",    f"{T} horn(0)",         HORN),
        ("gate_paddle",  f"{T} paddle(0)",       ACCENT),
    ]

VARIANTS = {
    "open_top": [("rim_clamp", "rim_clamp()", CLAMP), ("shims", "shims(6)", SHIM)]
                + core_parts(3)
                + [("ctx_glass", "glass_panel(6)", GLASS), ("ctx_water", "water()", WATER)],
    "lid_top":  [("lid_adapter", "translate([0,0,4]) lid_adapter()", CLAMP)]
                + core_parts(4 + 2 + 3)
                + [("ctx_glass", "glass_panel(6)", GLASS), ("ctx_water", "water()", WATER),
                   ("ctx_lid", "tank_lid_top()", LID)],
    "side_chute": [("rim_clamp", "rim_clamp()", CLAMP), ("shims", "shims(6)", SHIM),
                   ("slot_chute", "slot_chute()", THIN)]
                + core_parts(3)
                + [("ctx_glass", "glass_panel(6)", GLASS), ("ctx_water", "water()", WATER),
                   ("ctx_lid", "tank_lid_inset()", LID)],
}
# Z of the shelf top in each variant (gate pivot height) for the viewer
PIVOT = {"open_top": 3, "lid_top": 9, "side_chute": 3}

# Z-up (CAD) -> Y-up (glTF): (x, y, z) -> (x, z, -y)
ZUP_TO_YUP = np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]], float)

def build_glb(variant, parts):
    scene = trimesh.Scene()
    for name, expr, rgba in parts:
        m = scad_mesh(expr, f"{variant}_{name}")
        m.apply_transform(ZUP_TO_YUP)
        mat = trimesh.visual.material.PBRMaterial(
            name=name, baseColorFactor=[c/255 for c in rgba],
            metallicFactor=0.0, roughnessFactor=0.85 if rgba[3] == 255 else 0.1,
            alphaMode="BLEND" if rgba[3] < 255 else "OPAQUE", doubleSided=True)
        m.visual = trimesh.visual.TextureVisuals(material=mat)
        scene.add_geometry(m, node_name=name, geom_name=name)
    path = os.path.join(GLB_DIR, f"feeder_{variant}.glb")
    scene.export(path)
    print("wrote", path, os.path.getsize(path))

def export_stl(name, expr):
    m = scad_mesh(expr, "stl_" + name)
    path = os.path.join(STL_DIR, name + ".stl"); m.export(path)
    print("wrote", path, len(m.faces), "faces")

if __name__ == "__main__":
    for v, p in VARIANTS.items():
        build_glb(v, p)
    for name, expr in [
        ("assembly_open_top", "assembly_open(6, 0)"),
        ("assembly_lid_top", "assembly_lid(0)"),
        ("assembly_side_chute", "assembly_chute(0)"),
        ("floor", "floor_plate()"), ("tower_front", "tower_front()"),
        ("tower_back", "tower_back()"), ("tower_sides", "tower_sides()"),
        ("shelf", "shelf()"), ("shelf_supports", "shelf_supports()"),
        ("neck", "neck_tube()"), ("funnel", "funnel()"),
        ("hopper_lid", "hopper_lid()"), ("bay_cover", "bay_cover()"),
        ("paddle", "paddle(0)"), ("rim_clamp", "rim_clamp()"),
        ("lid_adapter", "lid_adapter()"), ("slot_chute", "slot_chute()"),
    ]:
        export_stl(name, expr)
