# Feeder hardware: hopper, servo gate and tank mounts

Physical design for the ESP32 fish feeder. It is built around the existing firmware (`feeder.ino`): one SG90 servo on **GPIO 18**, **0° = closed**, **90° = open for 0.7 s**.

![Side section](drawings/sheet1_core_open_top.png)

## The idea

The feeder is one **core** (hopper, funnel, neck, paddle gate, servo and ESP32 bay) that stands on one of three **mounts**:

1. **Open-top tank: rim clamp.** An upside-down U hangs on the glass. The glass presses against the inner leg and shims (or an M4 screw) fill the rest of the gap, so one clamp fits **4 to 10 mm** glass. The heavy part of the feeder sits outside the tank; only 30 mm reaches over the water, so the opening stays free.
2. **Tank with a lid: lid adapter.** The core stands on a plate with non-slip feet. A short drop tube goes into the feeding flap or a 32 mm hole.
3. **Lid you can't cut: side chute.** Rim clamp as in option 1, plus a slim chute that drops food through the cable gap at the back, behind the lid (needs at least 14 mm).

Food drops **straight down** from the gate into the water in all three, which is the most reliable path because nothing can clog on a slope.

## Files

| Path | What it is |
|---|---|
| `manual/feeder_cardboard_build_manual.pdf` | Printable 19-page A4 manual: cut list, how to cut each piece, assembly steps with pictures, 1:1 templates |
| `BUILD_GUIDE.md` | Step-by-step cardboard build, mount choice, shim table, tuning |
| `cad/feeder.scad` | Parametric OpenSCAD model (all sizes are named variables at the top) |
| `stl/` | One STL per part, plus the three full assemblies |
| `model/*.glb` | Coloured 3D scenes for each mount, viewable in any glTF viewer |
| `renders/` | Pictures of the feeder on a glass tank from several angles (open-top and lid versions) |
| `viewer/index.html` | Offline interactive 3D viewer (open in a browser) |
| `drawings/` | Dimensioned A3 drawings: sheet 1 (core sections), sheet 2 (mount options). SVG, PNG and PDF |
| `templates/cardboard_templates_A4.pdf` | 1:1 cut templates on A4 with cut, fold and glue lines (6 pages) |
| `tools/*.py` | Scripts that regenerate everything from the `.scad` file |

## Key sizes

| | mm |
|---|---|
| Footprint (W × D) | 90 × 115 |
| Height above glass | 152 |
| Reach over the water | 30 |
| Neck (food column) | 18 × 18 inside |
| Hopper volume | about 250 ml |
| Clamp gap | 11 (glass 4 to 10 + shims) |
| Servo shaft to outlet | 25 |
| Paddle swing radius | 39 (clears the walls either way) |

## Regenerating the outputs

Needs OpenSCAD and Python with `trimesh`, `cairosvg` and `pypdf`.

```bash
python3 hardware/tools/build_models.py     # STL + GLB
python3 hardware/tools/build_drawings.py   # A3 drawings
python3 hardware/tools/build_templates.py  # A4 cardboard templates
python3 hardware/tools/build_viewer.py     # viewer/index.html
```

The 2D scripts copy a few numbers from `feeder.scad` (marked at the top of each script). If you change a size in the `.scad` file, change it there too.
