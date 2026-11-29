// =====================================================================
//  Fish feeder: food hopper + servo gate + tank mounts
//  Works with the existing firmware (feeder.ino):
//    SG90 servo on GPIO 18, CLOSED_ANGLE = 0, OPEN_ANGLE = 90, open 0.7 s
// ---------------------------------------------------------------------
//  Units: millimetres.
//  Axes:  X = along the tank wall (left/right)
//         Y = across the wall. +Y points INTO the tank (over the water)
//         Z = up
//  Origin: Y = 0 is the INNER face of the glass, Z = 0 is the top edge
//          of the glass (or the top of the tank lid for the lid option).
//
//  Render one thing at a time with the `part` variable, for example:
//    openscad -o open_top.stl  -D 'part="assembly_open"'  feeder.scad
//    openscad -o paddle.stl    -D 'part="paddle"'         feeder.scad
//  Part names are listed at the bottom of this file.
// =====================================================================

part       = "assembly_open";
gate_angle = 0;     // 0 = closed (firmware CLOSED_ANGLE), 90 = open
glass      = 6;     // glass thickness to show in the open-top assembly (4..10)

$fn = 48;

/* [Material] */
t   = 3;     // corrugated cardboard (or printed wall) thickness
tc  = 1;     // thin card (cereal box) for funnel, neck and paddle

/* [Body / tower] */
W        = 90;    // width of floor and tower (X)
y_front  = 30;    // front of tower: how far it reaches over the water
y_back   = -45;   // back of tower
y_rear   = -85;   // rear edge of floor (electronics bay behind the tower)
tower_top = 146;  // top of tower walls, measured from the bottom of the floor

/* [Outlet and gate] */
y_out    = 16;    // centre of the food outlet (16 mm inside the glass)
neck     = 18;    // inner size of the square neck the food falls through
y_shaft  = y_out - 25;  // servo shaft sits 25 mm behind the outlet
shelf_z  = 33;    // underside of the servo shelf (floor top is z = t)
shelf_top = shelf_z + t;
drop_x   = 14;    // half width of the drop opening in the floor
drop_y0  = 5;     // drop opening starts 5 mm in from the glass
paddle_top = shelf_top - 13;          // paddle is glued under the horn
neck_bot   = paddle_top + 1;          // 1 mm gap above the paddle
zf0      = shelf_top + 10;            // bottom of funnel / top of neck
zf1      = zf0 + 60;                  // top of funnel (meets the walls)

/* [Clamp for open-top tanks] */
gap      = 11;    // fits glass up to 10 mm (fill the rest with shims)
clamp_w  = 60;    // clamp width (X)
leg_in   = 25;    // inner leg (inside the tank)
leg_out  = 45;    // outer leg (outside the tank, takes the load)

/* [Lid options] */
lid_hole = 32;    // hole to cut in a lid (or the feeding flap)
foot     = 2;     // rubber/foam feet under the lid adapter
chute_drop = 48;  // how far the side chute reaches below the clamp top

// ---------------------------------------------------------------------
//  Derived numbers
// ---------------------------------------------------------------------
xi = W/2 - t;             // inner half width of tower (42)
yi0 = y_back + t;         // inner back face (-42)
yi1 = y_front - t;        // inner front face (27)
n0 = y_out - neck/2;      // neck inner back (7)
n1 = y_out + neck/2;      // neck inner front (25)

// SG90 servo (approximate, measure yours!)
sv_len = 22.8; sv_w = 12.2; sv_tab_len = 32.2; sv_tab_t = 2.5;
sv_shaft_from_end = 5.9;
sv_above = 18.4;          // body above the tab face (sticks up when flipped)
sv_below = 4.3;           // body below the tab face (goes into the shelf)
sv_shaft = 12.6;          // shaft tip below the tab face

// =====================================================================
//  CORE (same for every mounting option). Core origin: floor bottom.
// =====================================================================

module floor_plate() {
    difference() {
        translate([-W/2, y_rear, 0]) cube([W, y_front - y_rear, t]);
        translate([-drop_x, drop_y0, -1]) cube([2*drop_x, yi1 - drop_y0, t + 2]);
    }
}

module tower_front() { translate([-W/2, yi1, t]) cube([W, t, tower_top - t]); }

module tower_back() {
    difference() {
        translate([-W/2, y_back, t]) cube([W, t, tower_top - t]);
        // access window for servo, paddle and wires
        translate([-30, y_back - 1, 8]) cube([60, t + 2, 62]);
    }
}

module tower_sides() {
    for (s = [-1, 1])
        translate([s > 0 ? xi : -W/2, yi0, t]) cube([t, yi1 - yi0, tower_top - t]);
}

module shelf_supports() {
    for (s = [-1, 1])
        translate([s > 0 ? xi - t : -xi, yi0, shelf_z - 8]) cube([t, yi1 - yi0, 8]);
}

module servo_slot_2d() {
    translate([-sv_w/2 - 0.2, y_shaft + sv_shaft_from_end - sv_len - 0.2])
        square([sv_w + 0.4, sv_len + 0.4]);
}

module shelf() {
    difference() {
        translate([-xi, yi0, shelf_z]) cube([2*xi, yi1 - yi0, t]);
        // hole for the neck
        translate([-neck/2 - tc - 0.5, n0 - tc - 0.5, shelf_z - 1])
            cube([neck + 2*tc + 1, neck + 2*tc + 1, t + 2]);
        // slot for the servo body (servo is mounted upside down, shaft pointing down)
        translate([0, 0, shelf_z - 1]) linear_extrude(t + 2) servo_slot_2d();
    }
}

module neck_tube() {
    difference() {
        translate([-neck/2 - tc, n0 - tc, neck_bot]) cube([neck + 2*tc, neck + 2*tc, zf0 - neck_bot + 4]);
        translate([-neck/2, n0, neck_bot - 1]) cube([neck, neck, zf0 - neck_bot + 6]);
    }
}

// Funnel: square at the bottom (neck), fills the tower at the top.
// Back face slopes at about 51 degrees, sides at about 61 degrees,
// front face is almost vertical (it rests against the tower front wall).
module funnel() {
    module frustum(o) {
        hull() {
            translate([-xi + o, yi0 + o, zf1 - 0.01]) cube([2*(xi - o), (yi1 - yi0) - 2*o, 0.01]);
            translate([-neck/2 - tc + o, n0 - tc + o, zf0]) cube([neck + 2*tc - 2*o, neck + 2*tc - 2*o, 0.01]);
        }
    }
    difference() {
        frustum(0);
        hull() {
            translate([-xi + tc, yi0 + tc, zf1 - 0.01]) cube([2*(xi - tc), (yi1 - yi0) - 2*tc, 1]);
            translate([-neck/2, n0, zf0 - 1]) cube([neck, neck, 0.01]);
        }
    }
}

module hopper_lid() {
    translate([-W/2, y_back, tower_top]) cube([W, y_front - y_back, t]);
    translate([-xi + 0.5, yi0 + 0.5, tower_top - t]) cube([2*xi - 1, yi1 - yi0 - 1, t]);
}

// Electronics bay cover (ESP32 lives here, behind the tower, away from water)
module bay_cover() {
    bh = 30;
    difference() {
        translate([-W/2, y_rear, t]) cube([W, y_back - y_rear, bh]);
        translate([-W/2 + t, y_rear + t, t - 1]) cube([W - 2*t, y_back - y_rear, bh - t + 1]);
        // USB cable hole in the back
        translate([-6, y_rear - 1, t]) cube([12, t + 2, 8]);
    }
}

// ---------------- moving parts ----------------------------------------
module paddle_2d() {
    hull() {
        translate([0, 0]) circle(r = 8);
        translate([0, y_out - y_shaft]) circle(r = 14);
    }
}

module paddle(angle = 0) {
    translate([0, y_shaft, paddle_top - 2]) rotate([0, 0, angle])
        difference() {
            linear_extrude(2) paddle_2d();
            translate([0, 0, -1]) cylinder(r = 1, h = 4);   // horn screw
        }
}

module horn(angle = 0) {
    translate([0, y_shaft, 0]) rotate([0, 0, angle]) {
        translate([0, 0, shelf_top - sv_shaft]) cylinder(r = 3.5, h = 4);
        translate([0, 0, shelf_top - sv_shaft]) linear_extrude(1.5)
            hull() { circle(r = 3.5); translate([0, -15]) circle(r = 2); }
    }
}

// SG90 servo, mounted upside down: tabs rest on the shelf, shaft points down
module servo_sg90() {
    yb0 = y_shaft + sv_shaft_from_end - sv_len;    // body back end
    yc  = yb0 + sv_len/2;
    translate([-sv_w/2, yb0, shelf_top - sv_below]) cube([sv_w, sv_len, sv_below + sv_above]);
    translate([-sv_w/2, yc - sv_tab_len/2, shelf_top]) cube([sv_w, sv_tab_len, sv_tab_t]);
    translate([0, y_shaft, shelf_top - 8.6]) cylinder(r = 5.9, h = 8.6 - sv_below + 0.01);
    translate([0, y_shaft, shelf_top - sv_shaft]) cylinder(r = 2.4, h = sv_shaft);
}

module esp32_board() {
    translate([-27.5, -79, t + 3]) cube([55, 28, 1.6]);
    translate([-27.5 + 33, -79 + 4, t + 4.6]) cube([18, 20, 3]);
}

module core_cardboard() {
    floor_plate(); tower_front(); tower_back(); tower_sides();
    shelf_supports(); shelf();
}

module core(angle = 0) {
    core_cardboard(); neck_tube(); funnel(); hopper_lid(); bay_cover();
    servo_sg90(); horn(angle); paddle(angle); esp32_board();
}

// =====================================================================
//  MOUNT 1: rim clamp for open-top tanks (glass 4..10 mm)
//  Inverted U that hangs on the glass. The glass is pushed against the
//  INNER leg; the leftover gap on the outside is filled with shims
//  (cardboard version) or closed with an M4 thumbscrew (printed version).
// =====================================================================
module rim_clamp() {
    difference() {
        union() {
            translate([-clamp_w/2, -gap - t, 0]) cube([clamp_w, gap + 2*t, t]);   // top
            translate([-clamp_w/2, 0, -leg_in]) cube([clamp_w, t, leg_in]);       // inner leg
            translate([-clamp_w/2, -gap - t, -leg_out]) cube([clamp_w, t, leg_out]); // outer leg
        }
        // M4 thumbscrew hole (printed version)
        translate([0, -gap - t - 1, -leg_out + 15]) rotate([-90, 0, 0]) cylinder(d = 4.5, h = t + 2);
    }
}

module shims(g = 6) {
    th = gap - g;
    if (th > 0.4) translate([-clamp_w/2, -gap, -leg_out + 8]) cube([clamp_w, th, 25]);
}

// =====================================================================
//  MOUNT 2: lid-top adapter. Sits on the lid over the feeding flap or a
//  32 mm hole. A short drop tube goes into the hole so food can't miss.
// =====================================================================
module lid_adapter() {
    // plate (same outline as the floor) on four feet
    translate([0, 0, foot]) difference() {
        translate([-W/2, y_rear, 0]) cube([W, y_front - y_rear, t]);
        translate([-neck/2 - tc, y_out - neck/2 - tc, -1]) cube([neck + 2*tc, neck + 2*tc, t + 2]);
    }
    for (x = [-W/2 + 3, W/2 - 18], y = [y_rear + 3, y_front - 18])
        translate([x, y, 0]) cube([15, 15, foot]);
    // drop tube
    translate([0, 0, foot]) difference() {
        translate([-neck/2 - tc, y_out - neck/2 - tc, -20]) cube([neck + 2*tc, neck + 2*tc, 20]);
        translate([-neck/2, y_out - neck/2, -21]) cube([neck, neck, 22]);
    }
}

// =====================================================================
//  MOUNT 3: rim clamp + slot chute, for lids you can't cut.
//  The chute hugs the inside of the glass and drops through the gap
//  that most lids leave at the back for cables and the filter.
// =====================================================================
module slot_chute() {
    top0 = drop_y0; top1 = yi1;   // matches the floor drop opening
    bot0 = t + 1;   bot1 = t + 9; // 8 mm deep slot right behind the inner leg
    zt = t; zb = t - chute_drop;
    difference() {
        hull() {
            translate([-drop_x - tc, top0 - tc, zt - 0.01]) cube([2*drop_x + 2*tc, top1 - top0 + 2*tc, 0.01]);
            translate([-18 - tc, bot0 - tc, zb]) cube([36 + 2*tc, bot1 - bot0 + 2*tc, 0.01]);
        }
        hull() {
            translate([-drop_x, top0, zt]) cube([2*drop_x, top1 - top0, 1]);
            translate([-18, bot0, zb - 1]) cube([36, bot1 - bot0, 0.01]);
        }
    }
}

// =====================================================================
//  Context (NOT parts): glass, water, tank lids. Only for pictures.
// =====================================================================
module glass_panel(g = 6) { translate([-130, -g, -150]) cube([260, g, 150]); }
module water()            { translate([-130, 0, -150]) cube([260, 160, 120]); }
module tank_lid_top()     {   // lid resting on the rim, with a feeding hole
    difference() {
        translate([-130, -6, 0]) cube([260, 166, 4]);
        translate([0, y_out, -1]) cylinder(d = lid_hole, h = 6);
    }
}
module tank_lid_inset()   {   // glass lid sitting 15 mm down, 20 mm cable gap at the back
    translate([-130, 20, -19]) cube([260, 140, 4]);
}

// =====================================================================
//  Assemblies
// =====================================================================
module assembly_open(g = glass, angle = gate_angle) {
    rim_clamp(); shims(g);
    translate([0, 0, t]) core(angle);
}
module assembly_lid(angle = gate_angle) {
    translate([0, 0, 4]) { lid_adapter(); translate([0, 0, foot + t]) core(angle); }
}
module assembly_chute(angle = gate_angle) {
    rim_clamp(); shims(6);
    translate([0, 0, t]) { core(angle); }
    slot_chute();
}

// =====================================================================
//  Part selector
// =====================================================================
if      (part == "assembly_open")  assembly_open();
else if (part == "assembly_lid")   assembly_lid();
else if (part == "assembly_chute") assembly_chute();
else if (part == "floor")          floor_plate();
else if (part == "tower_front")    tower_front();
else if (part == "tower_back")     tower_back();
else if (part == "tower_sides")    tower_sides();
else if (part == "shelf_supports") shelf_supports();
else if (part == "shelf")          shelf();
else if (part == "neck")           neck_tube();
else if (part == "funnel")         funnel();
else if (part == "hopper_lid")     hopper_lid();
else if (part == "bay_cover")      bay_cover();
else if (part == "paddle")         paddle(gate_angle);
else if (part == "horn")           horn(gate_angle);
else if (part == "servo")          servo_sg90();
else if (part == "esp32")          esp32_board();
else if (part == "rim_clamp")      rim_clamp();
else if (part == "shims")          shims(glass);
else if (part == "lid_adapter")    lid_adapter();
else if (part == "slot_chute")     slot_chute();
else if (part == "glass")          glass_panel(glass);
else if (part == "water")          water();
else if (part == "tank_lid_top")   tank_lid_top();
else if (part == "tank_lid_inset") tank_lid_inset();
