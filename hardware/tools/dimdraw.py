"""Small SVG helper: cardboard pieces with a length on every edge (cm).

Coordinates are in mm, y down. A drawing is shown at scale S (printed mm per
model mm). Text sizes and offsets are given in printed mm.
"""
import math

RED, GRN, INK, FOLD, GREY, TAN = "#c0392b", "#1e8449", "#111", "#1f5fbf", "#7b8691", "#f3d9a8"


def fmt(mm):
    """mm -> cm text, to the nearest 0.5 mm (9 -> '0.9', 31.5 -> '3.15')."""
    r = round(mm * 2) / 2
    s = f"{r/10:.2f}" if abs(r - round(r)) > 1e-6 else f"{r/10:.1f}"
    return s.rstrip("0").rstrip(".")


def inside(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


class Dwg:
    def __init__(self, S):
        self.S, self.el, self.bb = S, [], []

    def u(self, mm_printed):          # printed mm -> model units
        return mm_printed / self.S

    def _pts(self, pts):
        self.bb.extend(pts)

    def poly(self, pts, fill="none", cls="cut", stroke=INK, w=0.45, dash=None):
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"
        da = f' stroke-dasharray="{self.u(dash[0]):.2f} {self.u(dash[1]):.2f}"' if dash else ""
        self.el.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{self.u(w):.2f}"{da} stroke-linejoin="round"/>')
        self._pts(pts)

    def line(self, a, b, stroke=INK, w=0.3, dash=None):
        da = f' stroke-dasharray="{self.u(dash[0]):.2f} {self.u(dash[1]):.2f}"' if dash else ""
        self.el.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" '
                       f'stroke="{stroke}" stroke-width="{self.u(w):.2f}"{da}/>')
        self._pts([a, b])

    def circle(self, c, r, fill="#fff", stroke=INK, w=0.45, dash=None):
        da = f' stroke-dasharray="{self.u(dash[0]):.2f} {self.u(dash[1]):.2f}"' if dash else ""
        self.el.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{self.u(w):.2f}"{da}/>')
        self._pts([(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)])

    def text(self, p, s, size=3.2, color=RED, rot=0, anchor="middle", bold=True, halo=True):
        fs = self.u(size)
        tr = f' transform="rotate({rot:.1f} {p[0]:.2f} {p[1]:.2f})"' if rot else ""
        st = (f' stroke="#fff" stroke-width="{self.u(0.9):.2f}" paint-order="stroke" stroke-linejoin="round"' if halo else "")
        self.el.append(f'<text x="{p[0]:.2f}" y="{p[1]:.2f}" font-size="{fs:.2f}" fill="{color}" text-anchor="{anchor}" '
                       f'dominant-baseline="central" font-weight="{"bold" if bold else "normal"}"{st}{tr}>{s}</text>')
        w, h = len(s) * 0.6 * fs, fs
        x0 = {"middle": -w / 2, "start": 0, "end": -w}[anchor]
        a = math.radians(rot)
        for cx, cy in [(x0, -h / 2), (x0 + w, -h / 2), (x0, h / 2), (x0 + w, h / 2)]:
            self.bb.append((p[0] + cx * math.cos(a) - cy * math.sin(a), p[1] + cx * math.sin(a) + cy * math.cos(a)))

    def arrow(self, tip, d, color):
        L, W = self.u(1.8), self.u(0.7)
        n = (-d[1], d[0])
        b = (tip[0] - d[0] * L, tip[1] - d[1] * L)
        self.el.append(f'<path d="M{tip[0]:.2f},{tip[1]:.2f} L{b[0]+n[0]*W:.2f},{b[1]+n[1]*W:.2f} L{b[0]-n[0]*W:.2f},{b[1]-n[1]*W:.2f} Z" fill="{color}"/>')

    def dim(self, a, b, n, off, label=None, color=RED, size=3.2, ext=True):
        """Dimension a->b drawn `off` printed mm along unit normal n."""
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
        if L < 1e-6: return
        d = (dx / L, dy / L); o = self.u(off)
        p1 = (a[0] + n[0] * o, a[1] + n[1] * o); p2 = (b[0] + n[0] * o, b[1] + n[1] * o)
        if ext:
            g, e = self.u(0.8), self.u(1.2)
            self.line((a[0] + n[0] * g, a[1] + n[1] * g), (p1[0] + n[0] * e, p1[1] + n[1] * e), color, 0.2)
            self.line((b[0] + n[0] * g, b[1] + n[1] * g), (p2[0] + n[0] * e, p2[1] + n[1] * e), color, 0.2)
        self.line(p1, p2, color, 0.3)
        self.arrow(p1, (-d[0], -d[1]), color); self.arrow(p2, d, color)
        ang = math.degrees(math.atan2(dy, dx))
        if ang > 90.5: ang -= 180
        if ang <= -89.5: ang += 180
        k = self.u(1.0 + size * 0.5)
        m = ((p1[0] + p2[0]) / 2 + n[0] * k, (p1[1] + p2[1]) / 2 + n[1] * k)
        self.text(m, label if label is not None else fmt(L), size, color, ang)

    def edges(self, pts, modes=None, off=4.5, offs=None):
        """Outline with a length on every edge. modes[i]: 'dim' | 'text' | None."""
        N = len(pts)
        for i in range(N):
            mode = "dim" if modes is None else modes[i]
            if not mode: continue
            a, b = pts[i], pts[(i + 1) % N]
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
            n = (dy / L, -dx / L)
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if inside((mid[0] + n[0] * 0.3, mid[1] + n[1] * 0.3), pts): n = (-n[0], -n[1])
            o = off + (offs[i] if offs else 0) * self.S
            if mode == "dim":
                self.dim(a, b, n, o)
            else:
                ang = math.degrees(math.atan2(dy, dx))
                if ang > 90.5: ang -= 180
                if ang <= -89.5: ang += 180
                k = self.u(2.6)
                self.text((mid[0] + n[0] * k, mid[1] + n[1] * k), fmt(L), 3.2, RED, ang)

    # ---- positions inside a piece (green) -------------------------------------
    def hdim(self, x1, x2, y, label=None, color=GRN, above=True):
        if abs(x2 - x1) < 1e-6: return
        self.line((x1, y), (x2, y), color, 0.3)
        self.arrow((x1, y), (-1, 0), color); self.arrow((x2, y), (1, 0), color)
        k = self.u(2.4) * (-1 if above else 1)
        self.text(((x1 + x2) / 2, y + k), label or fmt(abs(x2 - x1)), 2.9, color)

    def vdim(self, y1, y2, x, label=None, color=GRN, right=True):
        if abs(y2 - y1) < 1e-6: return
        self.line((x, y1), (x, y2), color, 0.3)
        self.arrow((x, y1), (0, -1), color); self.arrow((x, y2), (0, 1), color)
        k = self.u(1.2) * (1 if right else -1)
        self.text((x + k, (y1 + y2) / 2), label or fmt(abs(y2 - y1)), 2.9, color, anchor="start" if right else "end")

    def hole(self, x, y, w, h, W, H, ref="top", label="in", fill="#fff", lx=None):
        """Rectangular cut-out with its size, plus green distances from the left and top/bottom edge."""
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill)
        s = f"{fmt(w)} × {fmt(h)}"
        if label == "in":
            rot = -90 if h > w * 1.3 else 0
            self.text((x + w / 2, y + h / 2), s, 2.7, RED, rot)
        elif label == "above":
            self.text((x + w / 2, y - self.u(2.4)), s, 2.7, RED)
        elif label == "right":
            self.text((x + w + self.u(1.5), y + h / 2), s, 2.7, RED, anchor="start")
        ly = y + h / 2 if lx is None else lx
        self.hdim(0, x, ly, above=True)
        if ref == "top": self.vdim(0, y, x + w / 2)
        elif ref == "bottom": self.vdim(y + h, H, x + w / 2)

    def svg(self, pad=1.5):
        xs = [p[0] for p in self.bb]; ys = [p[1] for p in self.bb]
        p = self.u(pad)
        x0, y0, x1, y1 = min(xs) - p, min(ys) - p, max(xs) + p, max(ys) + p
        w, h = x1 - x0, y1 - y0
        return (f'<svg viewBox="{x0:.2f} {y0:.2f} {w:.2f} {h:.2f}" style="width:{w*self.S:.1f}mm;height:{h*self.S:.1f}mm" '
                f'font-family="DejaVu Sans, Arial, sans-serif">{"".join(self.el)}</svg>')
