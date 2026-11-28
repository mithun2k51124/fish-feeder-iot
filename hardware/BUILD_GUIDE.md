# Cardboard build guide

This builds a full-size cardboard prototype of the food hopper, the servo gate and the tank mount. It takes about 2 to 3 hours. Once it works in cardboard, the same shapes can be 3D-printed from `stl/`.

## How it works (read this first)

1. Food sits in the **hopper**, a tall box.
2. A **funnel** inside the hopper guides the food into a small square **neck** (18 × 18 mm inside).
3. Under the neck is a flat **paddle**, glued to the servo horn. At 0° the paddle covers the bottom of the neck, so the food rests on it.
4. When the firmware runs `feedNow()`, the servo turns to **90° for 0.7 s**. The paddle swings out of the way, food falls through a hole in the floor straight into the water, and the servo goes back to 0°.
5. The servo hangs upside down from a **shelf** inside the tower, and the ESP32 sits in a small **bay** at the back, outside the tank and away from splashes.

No firmware change is needed: `CLOSED_ANGLE = 0`, `OPEN_ANGLE = 90` and the 0.7 s delay are what the design expects.

## Which mount do I build?

| Your tank | Build | What it does |
|---|---|---|
| Open top (no lid), glass 4 to 10 mm | **Option 1, rim clamp** (C7 + C8 shims) | Hangs on the back or side glass. Only 30 mm of the feeder sticks out over the water, so the opening stays free. |
| Lid with a feeding flap, or a plastic lid you can drill | **Option 2, lid adapter** (C12 + T6) | Sits on top of the lid. A short drop tube goes into the flap or a 32 mm hole. Lift it off when you open the lid. |
| Glass lid you can't cut, with a gap at the back for cables | **Option 3, side chute** (C7 + C8 + T8 to T11) | Clamps on the rim like option 1. A slim chute drops the food down through the cable gap, behind the lid. The gap must be at least 14 mm. |

The feeder itself (hopper, gate, servo, bay) is the same for all three. Only the part underneath changes.

## You need

- Corrugated cardboard about 3 mm thick (a delivery box)
- Thin card, such as a cereal box
- Craft knife, steel ruler, cutting mat
- Hot glue gun (fastest) or PVA wood glue, plus masking tape
- An empty ballpoint pen to score fold lines
- SG90 servo with its horns and screws, and the ESP32 board you already have
- Felt pads or foam tape (protects the glass and grips)
- Optional: a plastic lid (yogurt or takeaway) for a stiffer paddle, 2 binder clips

## Step by step

### 1. Print and cut

1. Print `templates/cardboard_templates_A4.pdf` at **100 % / Actual size**, not "Fit to page". Measure the black bar on any page: it must be exactly 50 mm.
2. Glue-stick the pages onto cardboard, or trace them.
   - Pages 1 to 4: corrugated (parts **C1 to C12**)
   - Pages 5 and 6: thin card (parts **T1 to T14**)
3. Cut on solid lines. Press hard along dashed blue lines with an empty pen so they fold cleanly. Red dotted lines are guides; don't cut them.
4. You only need C12 and T6 for option 2, and T8 to T11 for option 3.

### 2. Put the servo at 0° before anything else

Flash the firmware, power the ESP32 with the servo plugged in (brown to GND, red to 5V/VIN, orange to **GPIO 18**). On boot it runs `feederServo.write(0)`, so the shaft is now at 0°. Unplug it and don't turn the shaft by hand after this.

### 3. Build the tower

1. Glue the **front wall C2** standing up on the **floor C1**, flush with the edge marked FRONT.
2. Glue the **back wall C3** on the "tower back wall goes here" line, window at the bottom.
3. Glue the two **side walls C4** between them. Check the corners are square.
4. Glue a **shelf support strip C6** inside each side wall, its top edge on the "shelf underside" line.

### 4. Fit the servo and the paddle gate

1. Push the servo **shaft down** through the slot in the **shelf C5**, shaft end towards the neck hole, until the mounting tabs rest on the shelf. Hot-glue or screw the tabs.
2. Glue the 3 **paddle T7** layers into one stiff stack (or cut the same shape from a plastic lid).
3. Hot-glue the servo horn onto the paddle at the "shaft" mark, horn arm pointing away from the round end.
4. Press the horn onto the shaft so the round end points at the neck hole. This is the **closed** position. Add the small horn screw.

### 5. Add the neck

1. Fold the **neck T5** into a square tube and glue the tab.
2. Push it down through the neck hole in the shelf until its bottom edge is about **1 mm above the paddle**. A folded sheet of paper makes a good spacer. Glue it to the shelf.
3. Turn the horn gently by hand to 90° and back: the paddle must swing under the neck without touching. Then set it back to closed.

### 6. Install the shelf

Lower the shelf (with the servo, paddle and neck) into the tower from the top until it sits on the support strips. Glue it. Pass the servo cable out through the back window.

### 7. Build the funnel

1. Glue the four **funnel faces T1 to T4** into a funnel. The side tabs on LEFT and RIGHT go under the BACK and FRONT faces.
2. Lower it into the tower. The bottom tabs wrap around the top of the neck. The top tabs glue to the walls along the "funnel top edge" line.
3. Run tape along the inside seams so flakes can't catch.
4. Glue the **lid plug C10** under the **lid C9**, centred. It drops into the top of the tower.

### 8. Electronics bay

1. Put the ESP32 on the floor behind the tower, on a little foam.
2. Connect the servo (brown GND, red 5V, orange GPIO 18). A 470 µF capacitor across 5V and GND stops resets when the servo moves.
3. Fold the **bay cover C11** over it, open side against the tower, USB cable out of the notch. Tape the corners.

### 9. Mount it

**Option 1: open-top tank**

1. Score and fold the **clamp C7** into an upside-down U.
2. Glue its top to the underside of the floor on the "clamp underneath" rectangle, with the **short (25 mm) leg towards the front**. That leg goes inside the tank.
3. Stick felt or foam tape on the inside faces of both legs.
4. Hang it on the back or side glass. Push it so the glass touches the **inner** leg, then slide **shims C8** into the outside gap until it's snug (see the table below).
5. In cardboard you can also add two binder clips on the outer leg for extra grip.

| Glass | Gap to fill | Shims |
|---|---|---|
| 4 mm | 7 mm | 2 shims + 1 layer of thin card |
| 5 mm | 6 mm | 2 shims |
| 6 mm | 5 mm | 1 shim + 2 layers of thin card |
| 8 mm | 3 mm | 1 shim |
| 10 mm | 1 mm | felt or foam tape only |

**Option 2: tank with a lid**

1. Use the lid's feeding flap, or drill or cut a **32 mm hole** in a plastic lid. Never cut a glass lid.
2. Glue the **drop tube T6** (folded into a 20 mm square tube) into the hole of the **adapter plate C12**, sticking out underneath by about 15 mm.
3. Glue four rubber or felt feet in the corners, and glue the feeder floor on top so the floor's drop opening sits over the tube.
4. Stand it on the lid with the tube in the hole. Velcro strips let you lift it off when you open the lid. Keep it away from hot light fittings.

**Option 3: lid you can't cut**

1. Build the clamp as in option 1.
2. Glue the four **chute pieces T8 to T11** into a slim chute and glue its top tabs under the floor, around the drop opening. The BACK piece sits right against the clamp's inner leg.
3. Hang it in the cable gap at the back of the tank so the chute goes down between the glass and the lid.

### 10. Test and tune the portion

1. Put 2 tablespoons of food in the hopper and hold a cup under the outlet.
2. Press **FEED** on the dashboard 10 times (wait for the 5 s cooldown).
3. Weigh or count what came out, and divide by 10.
4. Too much per feed? Drop a **dose reducer** (T12 Ø6, T13 Ø8, T14 Ø10) down the funnel; it rests on top of the neck. Small pellets work with Ø6, flakes need Ø10 or no reducer.

## Troubleshooting

- **Food doesn't come out**: flakes are bridging. Use the bigger reducer or none, and tap the hopper. Pellets flow better than flakes.
- **Paddle rubs or the servo buzzes**: raise the neck a little, and check nothing touches the paddle at 90°.
- **ESP32 resets when feeding**: add the 470 µF capacitor, or power the servo from a separate 5 V supply with a shared GND.
- **The feeder leans**: add a shim, or move the clamp so the heavy back end sits over the outer leg.
- **Cardboard getting soft**: humidity. It's fine for testing; for daily use print the parts in PETG.

## Going from cardboard to 3D print

Everything is defined in `cad/feeder.scad` with named measurements at the top (glass gap, neck size, tower size). Open it in OpenSCAD, change a number, press F6 and export. Print in PETG (handles humidity better than PLA). For the printed clamp, use an M4 thumbscrew with a nut through the hole in the outer leg instead of shims.
