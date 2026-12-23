# Salvoclaw (No. 2693 of our own, grown from Clawitzer) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/salvoclaw.py -- <the export's Salvoclaw.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2693-Salvoclaw.jpg): Clawitzer reared up into a dragon of a gunner, a
# hunched blue trunk on eight armoured legs, a crested dragon's head with a stone jaw and an amber eye; the one cannon of
# a claw has become a battery of two barrels, slotted with amber light, carried on its +X arm under a great shoulder
# plate; on the other side a crab's pincer in an iron sleeve and over it a loader's grip of three jointed claws; black
# plates with lit vents down its back, and a tail swung up behind it to a fan.
# The bones lie low (the head's joint is at the waist, where it bows the whole trunk): weights ramp with height, and the
# battery, the pincer and the grip each move whole by shares of several bones (settle).
# For others: Barrel (a frame along a gun, with places on it for slots and rings), settle (rigid pieces shared out).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, smoothstep, unit, boxy, spline, tri, outward, sibling, args

cr, rt = sibling("cranialith"), sibling("raitenko")
Bird, ramp, steady, lay_eyes, Rocks, tone = cr.Bird, cr.ramp, cr.steady, cr.lay_eyes, cr.Rocks, cr.tone
cutout, cling, talon = sibling("totemsight").cutout, sibling("prismaria").cling, sibling("rimeripper").talon

BLUE, BLUE2, TEAL, TEAL2 = "#1F475D", "#183A50", "#2B6068", "#204A53"
SCALE = ("#22526B", "#39738C", "#133243")
JAW = ("#4F737C", "#7C9CA2", "#33505A")
PLATE = ("#25323A", "#475963", "#11181D")
GUN = ("#2E3D45", "#6A818C", "#141B20")
BARREL = ("#33545E", "#7BA3AC", "#172A31")
FIN = [(0, "#2A6072"), (0.5, "#3F7F8A"), (1, "#5E9FA4")]
AMBER, HOT, INK = "#FFB02E", "#FFE07A", "#0C1216"
LAMP = (0.6, 0.35, 0.05)
FRONT = unit(0.52, -0.85, 0.17)

BACK = [(0, 0.03, 0.15), (0, 0.022, 0.24), (0, -0.002, 0.34), (0, -0.032, 0.43), (0, -0.095, 0.5), (0, -0.168, 0.525), (0, -0.21, 0.528)]
BACKR = [0.082, 0.084, 0.088, 0.09, 0.07, 0.052, 0.046]
TAIL = [(0, 0.045, 0.175), (0.022, 0.135, 0.125), (0.068, 0.215, 0.13), (0.112, 0.262, 0.195), (0.128, 0.258, 0.29), (0.122, 0.228, 0.36), (0.12, 0.208, 0.4)]
TAILR = [0.078, 0.062, 0.05, 0.042, 0.034, 0.027, 0.022]
TURN = np.array([0.06, 0.13, 0.3])                                        # the middle of the tail's swing
HC = np.array([0, -0.232, 0.543])
GROW = 1.22


def settle(b, ob, parts, table):
    """Loose pieces whose names begin so take these shares of these bones, every point alike, so that each moves whole."""
    at = len(b.k.surfaces[b.k.name][0])
    for p in parts:
        n = len(p["V"]); hit = next((w for key, w in table if p["name"].startswith(key)), None)
        if hit:
            for g in ob.vertex_groups:
                g.remove(list(range(at, at + n)))
            for bone, w in hit.items():
                ob.vertex_groups[bone].add(list(range(at, at + n)), w, "REPLACE")
        at += n


class Barrel:
    """A gun's frame: o its breech, d the way it points, u its upper side; at(right, up, along) a place in it."""

    def __init__(self, b, o, d, u, bone, hand=1):
        self.b, self.bone, self.o, self.d = b, bone, np.array(o, float), unit(*d)
        u = np.array(u, float); self.u = unit(*(u - self.d * (u @ self.d))); self.r = np.cross(self.d, self.u) * hand

    def at(self, x, y, z):
        return self.o + self.r * x + self.u * y + self.d * z

    def turn(self, name, x, y, profile, metal, seg=22):
        V, F = lathe(self.at(x, y, 0), self.d, profile, seg=seg)
        self.b.add(name, (V, F), None, self.bone, tint=tone(V, F, metal), fuse=False, surface="metal")

    def box(self, name, x, y, z, metal, chamfer=0.25, glow=None):
        (x0, x1), (y0, y1), (z0, z1) = x, y, z; c = min(x1 - x0, y1 - y0, z1 - z0) * chamfer; P = []
        for a, i in ((x0, 1), (x1, -1)):
            for e, j in ((y0, 1), (y1, -1)):
                for f, k in ((z0, 1), (z1, -1)):
                    P += [self.at(a + i * c, e, f + k * c), self.at(a, e + j * c, f + k * c), self.at(a + i * c, e + j * c, f)]
        V, F = hull(P, 2.0)
        self.b.add(name, (V, F), None, self.bone, tint=tone(V, F, metal) if glow is None else np.tile(srgb(metal), (len(V), 1)), fuse=False, surface="metal", glow=glow)

    def slot(self, name, x, y, r, a, z, wide, long, lean=0.0, colour=AMBER):
        """A slot of light round a barrel: a the angle of its middle from the frame's right toward up, long and lean in radians and metres."""
        def at(u, v, h):
            t = np.asarray(u, float) / r + a; q = r + np.asarray(h, float)
            return self.at(x, y, 0) + self.r * (np.cos(t) * q)[..., None] + self.u * (np.sin(t) * q)[..., None] + self.d * np.asarray(v, float)[..., None]
        h, w = long * r / 2, wide / 2
        o = [(-h, z - lean - w * 0.4), (-h * 0.6, z - lean * 0.6 - w), (h * 0.6, z + lean * 0.6 - w), (h, z + lean - w * 0.4), (h, z + lean + w * 0.4), (h * 0.6, z + lean * 0.6 + w), (-h * 0.6, z - lean * 0.6 + w), (-h, z - lean + w * 0.4)]
        self.b.add(name, cutout(at, o, 0.0022, sunk=0.006, fine=0.012), colour, self.bone, fuse=False, glow=LAMP)


def add_body(k):
    k.add("trunk", tube(BACK[:5], BACKR[:5], seg=22), BLUE, "body")
    k.add("breast", ell((0, -0.055, 0.425), (0.1, 0.085, 0.092), rot=(28, 0, 0)), BLUE, "body")
    k.add("belly", ell((0, -0.02, 0.235), (0.092, 0.088, 0.1)), BLUE, "body")
    k.add("neck", tube(BACK[3:], BACKR[3:], seg=20), BLUE, "body")
    k.add("tail", tube(TAIL, TAILR), BLUE, "tail")
    # the three arms to where their irons take over
    k.add("gunarm", tube([(0.08, -0.045, 0.45), (0.122, -0.035, 0.395), (0.13, -0.05, 0.34)], [0.056, 0.046, 0.044]), BLUE, "body")
    k.add("pincerarm", tube([(-0.06, -0.03, 0.29), (-0.1, -0.05, 0.265), (-0.115, -0.075, 0.24)], [0.05, 0.043, 0.04]), TEAL, "body")
    k.add("griparm", tube([(-0.075, -0.05, 0.43), (-0.115, -0.05, 0.375), (-0.125, -0.085, 0.345), (-0.135, -0.125, 0.345)], [0.046, 0.034, 0.028, 0.023]), BLUE, "body")
    k.add("skull", ell(HC, (0.047, 0.056, 0.04)), BLUE, "head")
    k.add("snout", ell(HC + (0, -0.055, -0.013), (0.034, 0.044, 0.026), rot=(12, 0, 0), deform=boxy(2.5)), BLUE, "head")
    k.add("jaw", ell(HC + (0, -0.042, -0.045), (0.036, 0.055, 0.019), rot=(12, 0, 0), deform=boxy(2.6)), JAW[0], "head")
    k.add("hinge", ell(HC + (0.034, 0.006, -0.026), (0.019, 0.032, 0.026)), JAW[0], "head", mirror=True)


LEGS = [("leg{s}", (0.062, -0.052, 0.178), (0.112, -0.088, 0.135), (0.138, -0.102, 0.0)), ("leg{s}", (0.072, -0.012, 0.172), (0.142, -0.022, 0.14), (0.178, -0.03, 0.0)),
        ("hind{s}", (0.07, 0.03, 0.168), (0.138, 0.046, 0.13), (0.168, 0.056, 0.0)), ("hind{s}", (0.05, 0.062, 0.162), (0.096, 0.108, 0.112), (0.114, 0.132, 0.0))]


def add_legs(k):
    for i, (bone, a, m, e) in enumerate(LEGS):
        a, m, e = map(np.array, (a, m, e)); q = m + (e - m) * 0.42
        k.add(f"limb{i}", tube([a, m + (0, 0, 0.012), m + (e - m) * 0.12, q], [0.036, 0.0285, 0.026, 0.023], seg=14), BLUE, bone, mirror=True)


def irons_on_legs(b):
    for i, (bone, a, m, e) in enumerate(LEGS):
        a, m, e = map(np.array, (a, m, e)); d = unit(*(e - m)); o = unit(m[0], m[1] * 0.9, 0.22); o = unit(*(o - d * (o @ d))); x = np.cross(d, o); n = 0
        # its claw: a long blade, blue to a black point
        talon(b, f"foot{i}", [m + (e - m) * 0.3, m + (e - m) * 0.62 + o * 0.012, e + (0, 0, 0.004)], 0.05, o, bone, [(0, BLUE), (0.5, BLUE), (0.66, "#1C2E3A"), (1, "#101A21")], thick=0.95, mirror=True, m=8)
        for t, w, L in ((0.03, 0.0275, 0.056), (0.25, 0.0265, 0.054)):                                    # two lapped plates over the knee
            p = m + (e - m) * t + o * 0.0195; P = []
            for u, v, h in ((-1, -0.45, 0), (1, -0.45, 0), (-0.95, 0.3, 0), (0.95, 0.3, 0), (0, 1.0, 0.004), (0, -0.5, 0.0145), (0, 0.35, 0.0165), (-0.55, -0.5, 0.0095), (0.55, -0.5, 0.0095)):
                P += [p + x * u * w - o * abs(u) * 0.014 + d * v * L * 0.62 + o * h, p + x * u * w * 0.9 - o * (abs(u) * 0.014 + 0.012) + d * v * L * 0.55]
            V, F = hull(P, 4.0); b.add(f"greave{i}{n}", (V, F), None, bone, tint=tone(V, F, PLATE), fuse=False, mirror=True, surface="shell"); n += 1


def paints(k):
    L = spline(BACK, n=90); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    def round_(P):
        j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); o = P - L[j]; o = o - T[j] * (o * T[j]).sum(1, keepdims=True); o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
        f = np.cross(np.array([1.0, 0, 0]), T[j]); f /= np.linalg.norm(f, axis=1, keepdims=True); f = np.where((f[:, 1:2] > 0), -f, f)
        return j / 89, np.arccos(np.clip((o * f).sum(1), -1, 1))
    front = lambda P: (lambda t, a: inside(a - 0.98 - 0.2 * smoothstep(0.55, 0.8, t), 0.05) * inside(-P[:, 2] + 0.09, 0.01))(*round_(P))
    on = ["trunk", "breast", "belly", "neck"]
    k.paint(front, TEAL, on=on)
    def scutes(P):
        t, a = round_(P); s = t * 11 + 0.55 * a
        return inside(np.abs(s - np.round(s)) - 0.07, 0.09) * front(P)
    k.paint(lambda P: 0.6 * scutes(P), TEAL2, on=on)
    q = spline(TAIL, n=60)
    def under(P):
        j = ((P[:, None] - q[None]) ** 2).sum(2).argmin(1); o = P - q[j]; w = TURN - q[j]; w = w / np.linalg.norm(w, axis=1, keepdims=True)
        return inside((o * w).sum(1) + 0.018, 0.006), j
    k.paint(lambda P: under(P)[0], TEAL, on=["tail"])
    k.paint(lambda P: (lambda m, j: 0.6 * m * inside(np.abs(j / 5.5 - np.round(j / 5.5)) - 0.05, 0.06))(*under(P)), TEAL2, on=["tail"])


def shield(b, name, p, up, out, w, L, bone, horn=0.0, bend=0.35, metal=PLATE, thick=0.014, m=9):
    """A curved plate lying across a back: w half across, L long, its outer edge drawn up to a hooked point."""
    p, up = np.array(p, float), unit(*up); out = np.array(out, float); out = unit(*(out - up * (out @ up))); x = np.cross(up, out); V = []
    u = np.linspace(-1, 1, m); rows = []
    for v, h, g in ((-0.55, -0.004, 0.92), (0.0, 0.006, 1.0), (0.5, 0.013, 0.97), (0.62, 0.012, 0.9)):
        rows.append(p + x[None] * (u * w * g)[:, None] + up[None] * ((v * L + 0.10 * L * (1 - u * u) * (v > 0.3))[:, None] if np.ndim(v * L + 0.10 * L * (1 - u * u) * (v > 0.3)) else 0) + out[None] * (h - bend * w * u * u)[:, None])
    top = np.stack(rows); low = top - out * thick; n = len(rows); V = np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)]); o = n * m; g = lambda i, j: i * m + j; F = []
    for i in range(n - 1):
        for j in range(m - 1):
            F += [[g(i, j), g(i, j + 1), g(i + 1, j + 1), g(i + 1, j)], [o + g(i, j), o + g(i + 1, j), o + g(i + 1, j + 1), o + g(i, j + 1)]]
        for j, f in ((0, 0), (m - 1, 1)):
            q = [g(i, j), g(i + 1, j), o + g(i + 1, j), o + g(i, j)]; F.append(q[::-1] if f else q)
    for j in range(m - 1):
        for i, f in ((0, 1), (n - 1, 0)):
            q = [g(i, j), g(i, j + 1), o + g(i, j + 1), o + g(i, j)]; F.append(q if not f else q[::-1])
    V, F = outward((V, F)); lit = np.concatenate([np.tile(1 - 0.25 * np.abs(u), n), np.full(o, 0.55)]); lit[2 * m:3 * m] *= 1.45
    b.add(name, (V, F), None, bone, tint=np.clip(tone(V, F, metal) * lit[:, None], 0, 1), fuse=False, surface="shell")
    if horn:
        r = p + up * L * 0.42 + out * 0.004
        W, G = hull([r + x * 0.018 - up * 0.02, r - x * 0.018 - up * 0.02, r + x * 0.013 + up * 0.016, r - x * 0.013 + up * 0.016, r - up * 0.03 + out * 0.008, r + out * horn * 0.55 + up * horn * 0.32 + x * 0.006, r + out * horn * 0.55 + up * horn * 0.32 - x * 0.006, r + out * horn * 0.8 + up * horn * 0.85])
        b.add(name + "horn", (W, G), None, bone, tint=tone(W, G, metal), fuse=False, surface="shell")
    return lambda a, v, h: p + x * a * w + up * v * L + out * (h + 0.006 - bend * w * a * a)


def add_back(b, tree):
    """The plates down its back, each with a lit vent either side of its ridge, and on along the tail."""
    L = spline(BACK, n=90); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); n = 0
    for j, w, long, horn, vent in ((70, 0.058, 0.066, 0.05, 0), (59, 0.075, 0.075, 0.07, 1), (49, 0.088, 0.08, 0.075, 1), (39, 0.09, 0.08, 0.075, 1), (29, 0.088, 0.078, 0.068, 1), (19.5, 0.084, 0.078, 0.055, 1), (10, 0.08, 0.075, 0.035, 0)):
        j = int(j); o = np.cross(T[j], (1.0, 0, 0)); o = o / np.linalg.norm(o); o = o if o[1] + 0.3 * o[2] > 0 else -o
        h = tree.ray_cast(Vector(L[j] + o * 0.2), Vector(-o)); p = np.array(h[0]) + o * 0.009
        at = shield(b, f"back{n}", p, T[j], o, w, long, "body", horn, bend=0.52); n += 1
        if vent:
            for s in (1, -1):
                x = np.cross(T[j], o); q = at(0.52 * s, 0.02, 0.0045); tilt = unit(*(o + x * s * 0.55)); y = unit(*(T[j] - tilt * (T[j] @ tilt))); z = np.cross(y, tilt)
                for nm, a, c, d, col, gl in (("frame", 0.0165, 0.0225, 0.0, PLATE[2], None), ("vent", 0.0105, 0.0165, 0.0035, AMBER, LAMP)):
                    V, F = hull([q + z * a * u + y * c * (v + 0.25 * u) + tilt * (d + e) for u in (-1, 1) for v in (-1, 1) for e in (-0.006, 0.0045)])
                    b.add(f"back{nm}{n}{s}", (V, F), None, "body", tint=np.tile(srgb(col), (len(V), 1)), fuse=False, glow=gl)
    q = spline(TAIL, n=100); G = np.gradient(q, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); r = np.interp(np.linspace(0, 1, 100), np.linspace(0, 1, len(TAILR)), TAILR)
    for i, j in enumerate((14, 24, 34, 43, 52, 61, 70, 79, 88)):
        w = unit(*(TURN - q[j])); w = unit(*(w - G[j] * (w @ G[j]))); z = r[j] / 0.05
        shield(b, f"tailplate{i}", q[j] + w * (r[j] + 0.004), G[j], w, r[j] * 1.02, 0.05 * z ** 0.6, "tail", 0.0, bend=0.55, thick=0.011)
    # the fan at its end
    e, d = q[-1], G[-1]; f = unit(0.5, -0.8, 0.1); x = unit(*np.cross(d, f)); f = np.cross(x, d); g = sibling("glacirune")
    for i, (a, long, wide, off) in enumerate(((-52, 0.11, 0.021, 0.0), (-27, 0.15, 0.027, 0.004), (-3, 0.135, 0.025, 0.008), (21, 0.16, 0.028, 0.003), (46, 0.115, 0.022, -0.002))):
        a = math.radians(a); v = unit(*(d * math.cos(a) + x * math.sin(a))); s = np.cross(v, f); m = 14; t = np.linspace(0, 1, m); P = np.array([e - d * 0.012 + f * off + v * long * k + s * (0.028 * math.copysign(1, a) * k * k) for k in t])
        w = wide * np.interp(t, [0, 0.35, 0.62, 0.8, 1], [0.5, 1, 0.95, 0.6, 0.03]); l = w * (1 - 0.35 * ((t > 0.55) & (t < 0.68)))
        shp, k_, c, sd = g.vane(P, w, l, f, 0.018); C = ramp(k_, FIN); C[c == 0] *= 0.7; b.add(f"tailfan{i}", shp, None, "tail", tint=C, fuse=False, surface="shell")


def add_guns(b, rocks):
    # the shoulder's two lapped plates, blue under them
    c = np.array([0.1, -0.048, 0.462])
    for i, (up, w, L, o, drop) in enumerate((((-0.5, 0, 0.86), 0.078, 0.082, 0.064, 0.0), ((-0.12, 0, 1), 0.07, 0.062, 0.068, -0.054))):
        out = unit(1, -0.12, 0.45 - 0.35 * i); shield(b, f"pauldron{i}", c + out * o + np.array((0.0, 0, drop)), up, out, w, L, "head", 0.0, bend=0.8, thick=0.016)
    B = Barrel(b, (0.152, -0.045, 0.278), (-0.07, -0.88, 0.44), (0.12, 0.2, 1), "armR", hand=-1)
    X = 0.006
    for nm, x, y, r, z0, z1 in (("gunup", -X, 0.034, 0.0305, 0.03, 0.302), ("gunlow", X, -0.035, 0.0365, 0.03, 0.312)):
        B.turn(nm, x, y, [(0, z0), (r * 1.12, z0), (r * 1.12, z0 + 0.05), (r, z0 + 0.055), (r, z1 - 0.045), (r * 1.1, z1 - 0.042), (r * 1.1, z1), (r * 0.98, z1 + 0.005), (r * 0.7, z1 + 0.005), (r * 0.66, z1 - 0.012), (r * 0.66, z1 - 0.03), (0, z1 - 0.03)], BARREL, seg=26)
        B.turn(nm + "bore", x, y, [(0, z1 - 0.026), (r * 0.69, z1 - 0.026), (r * 0.69, z1 - 0.002), (r * 0.64, z1 - 0.002), (r * 0.6, z1 - 0.018), (0, z1 - 0.018)], ("#05080A", "#0B1013", "#020304"), seg=20)
        B.turn(nm + "cuff", x, y, [(0, z0 + 0.03), (r * 1.24, z0 + 0.03), (r * 1.24, z0 + 0.074), (r * 1.16, z0 + 0.08), (0, z0 + 0.08)], GUN)
        B.turn(nm + "breech", x, y, [(0, -0.035), (r * 0.7, -0.035), (r * 0.82, -0.027), (r * 0.82, 0.0), (r * 0.98, 0.004), (r * 0.98, z0 + 0.02), (0, z0 + 0.02)], GUN)
    for i, z in enumerate((0.145, 0.176, 0.207)):                                                        # the slots of light
        B.slot(f"gunslotA{i}", -X, 0.034, 0.0305, 0.35, z, 0.0105, 1.5, 0.006)
    for i, z in enumerate((0.14, 0.177, 0.214, 0.25)):
        B.slot(f"gunslotB{i}", X, -0.035, 0.0365, 0.1, z, 0.0125 if i < 3 else 0.009, 1.75 if i < 3 else 0.8, 0.0075)
    B.slot("gunband", X, -0.035, 0.0365 * 1.24, -0.15, 0.09, 0.014, 2.1, 0.0)
    # the housing over the breeches with its furnace window, a rib over it, sights on both muzzles
    B.box("gunhouse", (0.004, 0.049), (0.006, 0.07), (0.018, 0.112), GUN, 0.28)
    B.box("gunrib", (-0.028, 0.026), (0.062, 0.079), (0.03, 0.11), PLATE, 0.3)
    B.box("gunwindow", (0.044, 0.0515), (0.022, 0.056), (0.038, 0.096), HOT, 0.12, glow=LAMP)
    for i, z in enumerate((0.05, 0.064, 0.078)):
        B.box(f"gunbar{i}", (0.048, 0.0545), (0.018, 0.042), (z, z + 0.0055), PLATE, 0.2)
    B.box("gunspine", (0.038, 0.056), (-0.012, 0.01), (0.03, 0.126), GUN, 0.4)
    for nm, x, y, r, z in (("gunsightA", -X, 0.034, 0.0305, 0.275), ("gunsightB", X, -0.035, 0.0365, 0.286)):
        B.box(nm, (x - 0.008, x + 0.008), (y + r, y + r + 0.013), (z, z + 0.022), PLATE, 0.3)
    B.box("gunmount", (-0.05, 0.0), (-0.03, 0.035), (0.0, 0.075), GUN, 0.3)


def add_pincer(b):
    B = Barrel(b, (-0.108, -0.055, 0.262), (-0.3, -0.72, -0.62), (0, -0.6, 0.8), "body"); r = 0.058
    B.turn("pincersleeve", 0, 0, [(0, 0.0), (r * 0.82, 0.0), (r * 0.98, 0.012), (r, 0.04), (r * 0.95, 0.044), (r * 0.95, 0.05), (r * 1.06, 0.054), (r * 1.1, 0.1), (r * 1.02, 0.128), (r * 0.8, 0.134), (0, 0.134)], PLATE, seg=26)
    B.box("pincerlid", (-0.034, 0.034), (r * 0.9, r * 1.24), (0.03, 0.118), GUN, 0.35)
    B.box("pincerkeel", (-0.013, 0.013), (r * 1.2, r * 1.38), (0.05, 0.095), PLATE, 0.45)
    for i, (x, y, z, q) in enumerate(((0.048, 0.044, 0.108, 0.0105), (0.028, 0.066, 0.042, 0.0055), (0.028, 0.066, 0.106, 0.0055), (-0.048, 0.044, 0.108, 0.009))):
        o = B.at(x, y, z); n = unit(*(B.r * x + B.u * y)); V, F = lathe(o, n, [(0, 0), (q, 0), (q, 0.003), (q * 0.6, 0.006), (0, 0.007)], seg=14); b.add(f"pincerlamp{i}", (V, F), AMBER, "body", fuse=False, glow=LAMP)
        V, F = lathe(o, n, [(0, -0.004), (q * 1.55, -0.004), (q * 1.5, 0.0015), (0, 0.0015)], seg=14); b.add(f"pincerstud{i}", (V, F), None, "body", tint=tone(V, F, GUN), fuse=False)
    n = unit(0.55, -0.72, 0.42)
    st = [(0, "#1B435E"), (0.35, "#296080"), (0.8, "#265873"), (1, "#18394E")]
    A = [B.at(-0.026, 0.006, 0.11), B.at(-0.06, 0.012, 0.165), B.at(-0.05, 0.004, 0.222), B.at(-0.006, -0.006, 0.262)]
    C = [B.at(0.032, -0.004, 0.11), B.at(0.054, -0.004, 0.152), B.at(0.05, -0.008, 0.2), B.at(0.018, -0.012, 0.24)]
    talon(b, "pincerbig", A, 0.074, n, "body", st, thick=0.85, m=14); talon(b, "pincerlittle", C, 0.056, n, "body", st, thick=0.85, m=12)
    for nm, Q, w, sg in (("A", A, 0.074, 1), ("C", C, 0.056, -1)):                                          # a saw's teeth on the inner edges
        S = spline(Q, n=41)
        for i, j in enumerate((14, 19, 24, 29)):
            d = unit(*(S[j + 1] - S[j - 1])); x = np.cross(d, n) * 1.0; mid = (np.array(A[2]) + np.array(C[2])) / 2; x = x if x @ (mid - S[j]) > 0 else -x; p = S[j] + x * w * 0.37 * (1 - 0.35 * j / 40)
            b.add(f"pincertooth{nm}{i}", hull([p + d * 0.009, p - d * 0.009, p + n * 0.007, p - n * 0.007, p + x * 0.015 + d * 0.003]), "#2A5E78", "body", fuse=False, surface="shell")


def add_grip(b):
    B = Barrel(b, (-0.132, -0.112, 0.345), (-0.18, -0.95, 0.12), (0, 0, 1), "body")
    B.box("gripsleeve", (-0.027, 0.027), (-0.026, 0.024), (0.0, 0.068), SCALE, 0.35)
    B.box("griptop", (-0.019, 0.019), (0.019, 0.032), (0.008, 0.072), PLATE, 0.35)
    B.box("griphub", (-0.02, 0.02), (-0.016, 0.018), (0.062, 0.088), GUN, 0.35)
    for i, (x, y, dx, dy) in enumerate(((-0.004, 0.015, -0.1, 1.0), (0.016, -0.009, 0.75, -0.55), (-0.018, -0.011, -0.8, -0.55))):
        a = B.at(x, y, 0.08); m = B.at(x + dx * 0.022, y + dy * 0.022, 0.108); e = B.at(x + dx * 0.02, y + dy * 0.018, 0.152); f = B.at(x + dx * 0.006, y + dy * 0.0, 0.17)
        V, F = outward(tube([a, m], [0.0085, 0.0085], seg=8, per=1)); b.add(f"gripbone{i}", (V, F), None, "body", tint=tone(V, F, GUN), fuse=False, surface="metal")
        V, F = lathe(m - B.r * 0.009, B.r, [(0, 0), (0.0115, 0), (0.0115, 0.018), (0, 0.018)], seg=12); b.add(f"gripjoint{i}", (V, F), None, "body", tint=tone(V, F, PLATE), fuse=False, surface="metal")
        n = unit(*(B.r * dx + B.u * dy + B.d * 0.3)); talon(b, f"gripclaw{i}", [m, (m + e) / 2 + n * 0.005, e, f], 0.0215, n, "body", [(0, "#2F6E94"), (0.6, "#28617F"), (1, "#122733")], thick=1.0, m=8)


def add_head(b, tree, rocks):
    k = b.k; H = HC; cast = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    # the crest: horns, then rows of pointed scales lying back over the skull
    for i, (p, d, L, r) in enumerate((((0.02, 0.012, 0.034), (0.28, 0.7, 1), 0.1, 0.017), ((0.036, 0.026, 0.018), (0.62, 1, 0.42), 0.075, 0.0145), ((0.04, 0.03, -0.004), (0.75, 1, 0.02), 0.06, 0.013))):
        a = H + np.array(p); d = unit(*d); u = unit(0, -0.4, 1); talon(b, f"horn{i}", [a - d * 0.012, a + d * L * 0.5 - u * 0.004 * (i == 0), a + d * L + u * 0.02 * (i == 0)], r * 2.3, unit(0.6, -0.7, 0.4), "head", [(0, SCALE[0]), (0.45, SCALE[1]), (1, "#173449")], thick=0.95, mirror=True, m=8)
    for p, d, L, r in (((0.0, -0.022, 0.038), (0, 0.7, 0.85), 0.045, 0.0165), ((0.0, 0.008, 0.038), (0, 0.9, 0.8), 0.058, 0.018), ((0.022, -0.03, 0.034), (0.35, 0.65, 0.85), 0.042, 0.0145), ((0.036, -0.01, 0.026), (0.6, 0.85, 0.7), 0.044, 0.015), ((0.0, 0.036, 0.03), (0, 1, 0.5), 0.055, 0.018), ((0.026, 0.03, 0.028), (0.35, 1, 0.55), 0.05, 0.0165),
                       ((0.046, -0.014, 0.002), (1, 0.9, 0.3), 0.034, 0.012), ((0.0, -0.046, 0.026), (0, 0.45, 1), 0.026, 0.011)):
        rocks.spike(H + np.array(p), d, L, r, SCALE, "head", sides=6, flat=0.62, across=np.cross(unit(*d), (0, -0.5, 1)) if p[0] == 0 else None, mirror=p[0] > 0, blunt=0.08, name="scale")
    for s in (1, -1):                                                                                      # the brow, hard down over the eye
        P = [H + np.array(q) * (s, 1, 1) for q in ((0.012, -0.066, 0.012), (0.014, -0.05, 0.026), (0.036, -0.036, 0.031), (0.054, -0.006, 0.03), (0.052, 0.008, 0.02), (0.05, -0.016, 0.0165), (0.034, -0.052, 0.0095), (0.014, -0.03, 0.03))]
        rocks.put("brow", P, SCALE, "head", merge=4.0)
    for p, d, L, r in (((0.0, -0.092, -0.046), (0, -0.35, -1), 0.03, 0.0125), ((0.02, -0.085, -0.05), (0.25, -0.2, -1), 0.034, 0.012), ((0.028, -0.052, -0.055), (0.4, 0.1, -1), 0.026, 0.0105), ((0.044, 0.012, -0.032), (1, 0.9, 0.0), 0.05, 0.0145), ((0.04, 0.01, -0.052), (0.9, 0.7, -0.6), 0.034, 0.012), ((0.0, -0.094, 0.006), (0, -0.2, 1), 0.016, 0.0095)):
        rocks.spike(H + np.array(p), d, L, r, JAW, "head", sides=6, mirror=p[0] > 0, blunt=0.1, name="stone")
    P = [cast((x, -0.6, H[2] - 0.0315), (0, 1, 0)) for x in (0.0, 0.015, 0.026)] + [cast((0.3, H[1] + y, H[2] + z), (-1, 0, 0)) for y, z in ((-0.058, -0.03), (-0.034, -0.028), (-0.008, -0.02))]
    for s in (1, -1):
        k.add(f"mouth{s}", outward(tube([p * (s, 1, 1) for p in P], [0.0036, 0.0036, 0.0036, 0.0036, 0.0036, 0.002], seg=6, per=3)), INK, "head", fuse=False)
    for i, t in enumerate((1.6, 2.6, 3.5)):
        q = P[int(t)] + (P[int(t) + 1] - P[int(t)]) * (t % 1); up = i % 2
        rocks.spike(q + (0, 0, -0.005 if up else 0.005), (0.12, -0.05, 1 if up else -1), 0.017, 0.0058, ("#A9BFC0", "#D3E0DE", "#6E878B"), "head", mirror=True, blunt=0.1, name="tooth")
    k.decal(H + (0.017, -0.1, -0.003), unit(0.6, -1, 0.35), (0.0055, 0.0035), INK, eps=0.002, mirror=True, rings=5, segs=20)
    big = b.grow((0, -0.175, 0.528), GROW)
    for d in k.decals:
        d["c"] = big(d["c"]); d["half"] = tuple(GROW * h for h in d["half"])
    # the two gills lit in its throat
    for i, (y, z) in enumerate(((-0.15, 0.505), (-0.118, 0.482))):
        p = cast((0.3, y, z), (-1, 0, 0)); b.k.add(f"gill{i}", outward(ell(p, (0.004, 0.0062, 0.0135), rot=(18, 0, 0), sub=2)), AMBER, "body", fuse=False, mirror=True, glow=LAMP)
    return big


EYE = [(-1.0, -0.3), (-0.35, 0.12), (1.0, 0.66), (1.0, 0.0), (0.65, -0.55), (0.1, -0.8), (-0.6, -0.66)]


def look(u, v):
    r = np.hypot(u + 0.05, v + 0.1)
    return ramp(np.clip(r, 0, 1), [(0, "#FFF3B0"), (0.4, "#FFD84A"), (0.75, "#FFA41F"), (1, "#E8741A")])


def salvoclaw(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(k); add_legs(k); paints(k)
    tree = b.skin(0.0062, 3); rocks = Rocks(b, tree, 5)
    big = add_head(b, tree, rocks); irons_on_legs(b); add_back(b, tree); add_guns(b, rocks); add_pincer(b); add_grip(b)
    low = ("trunk", "breast", "belly", "neck", "gunarm", "pincerarm", "griparm")
    names = [p["name"] for p in k.parts if p["fuse"]]
    def weigh(P, W, bones):                                     # the trunk bows from the waist: the head's bone has it by height
        q = W[:, bones["body"]].copy(); a = smoothstep(0.19, 0.42, P[:, 2]); W[:, bones["body"]] = q * (1 - a); W[:, bones["head"]] += q * a
        return W
    k.weigh = weigh
    parts = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0062, smooth=3, band=0.0055, wband=0.04)
    cling(b, ob, parts, ("back", "gill", "pauldron"))
    settle(b, ob, parts, [("gun", {"armR": 0.22, "head": 0.58, "body": 0.2}), ("pincer", {"head": 0.3, "body": 0.7}), ("grip", {"head": 0.72, "body": 0.28})])
    N = [unit(0.76 * s, -0.64, 0.12) for s in (1, -1)]
    E = [(steady(k, big(HC + np.array((0.04 * s, -0.041, 0.0035))), n, reach=0.0024), n) for s, n in zip((1, -1), N)]
    half = (0.0232, 0.0198)
    def lay(state):
        lay_eyes(k, state, E, half, EYE, look, BLUE, INK, rimwide=1.36, shut=1.0, line=0.19, rings=24, segs=72, lift=-0.0012)
        rt.glass(b, state, E, half, EYE, look, scale=0.95, lift=0.0055)
    rt.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    salvoclaw(*args())
