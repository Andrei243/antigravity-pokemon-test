# Clamspire (No. 2091 of our own, grown from Cloyster) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clamspire.py -- <the export's Clamspire.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2091-Clamspire.jpg): Cloyster's spiked shell has gone on growing,
# shell upon shell, into a reef of its own: a spire of ribbed clams in rose and violet, frozen together, ice running
# down from the lip of each and standing in ragged blades at its foot, white thorns and barnacles all over it. Low on its
# front gapes the oldest shell, and in its dark the pearl is no mean face any more but a mild one, with wide shy eyes;
# higher up, on the right, a small shell has opened too, and there is a second pearl in it.
# The skeleton is one bone. It hangs clear of the ground as its export does, so it is closed underneath.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, loop, sheet, srgb, inside, smoothstep, unit, axes, polygon, eye_look, on_ell, spread, outward, sibling, args

steady = sibling("tripluma").steady
lick = sibling("kirinine").lick

ROSE, ROSE2, VIOLET, VIOLET2, PALE = "#CDB3DD", "#B99FCF", "#A3A8D8", "#8A8EC6", "#BECAE8"
LINING, DEEP, LIP, THORN, ICE, ICE2 = "#4E4A6A", "#35324E", "#E2D2EA", "#F8FAFD", "#CBE8F0", "#A9D2E2"
PEARL, SHEEN, HALO, INK, BARN, HOLE = "#5C6A88", "#B4DDE2", "#A8D4E0", "#161726", "#D9D3E6", "#A59DC2"


def girth(z):
    """How far from its middle the reef's core reaches at the height z."""
    return float(np.interp(z, [0.16, 0.28, 0.45, 0.65, 0.85, 1.0, 1.15, 1.3, 1.4], [0.33, 0.335, 0.285, 0.225, 0.175, 0.135, 0.095, 0.06, 0.03]))


def on_core(a, z, lean=0.32, lift=0.0):
    """A place on the core, a degrees round from the front toward +X at the height z, and the way it faces."""
    q = math.radians(a)
    e = np.array([math.sin(q), -math.cos(q), 0])
    return np.array([0, 0.02, z]) + e * (girth(z) + lift) * (1, 0.95, 1), unit(e[0], e[1], lean)


def thorn(k, name, p, d, L, r, sunk=0.3):
    """A white thorn: a six-sided cone, its root sunk."""
    p, d = np.array(p, float), unit(*d)
    a, b = axes(d)
    k.add(name, hull([p + d * L * f + (a * math.cos(t) + b * math.sin(t)) * r * g for f, g in ((-sunk, 0.9), (0.12, 1.0), (0.55, 0.52)) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)] + [p + d * L], merge=2), THORN, "body", fuse=False, surface="shell")


def barnacle(k, name, p, d, r):
    p, d = np.array(p, float), unit(*d)
    k.add(name, lathe(p, d, [(0, -r * 0.8), (r * 1.15, -r * 0.8), (r, r * 0.45), (r * 0.62, r * 0.7), (0, r * 0.7)], seg=9), BARN, "body", fuse=False, surface="shell")
    k.add(name + "h", lathe(p + d * r * 0.66, d, [(0, -r * 0.3), (r * 0.48, -r * 0.3), (r * 0.44, r * 0.14), (0, r * 0.14)], seg=9), HOLE, "body", fuse=False, surface="shell")


def scallop(k, name, c, n, up, w, h, deep, colour, ribs=5, seed=0):
    """A closed clam seen from outside: a fan of ribs from its hinge (against up) to a scalloped lip, bellied out along n;
    gives back a function for places on it: (across -1..1, from hinge 0 to lip 1)."""
    n = unit(*n); up = np.array(up, float); up = unit(*(up - n * (up @ n))); side = np.cross(up, n)
    c = np.array(c, float)
    def at(u, v):
        t = (u * 2 - 1)
        v2 = 0.05 + 0.95 * v
        rib = np.abs(np.cos(t * math.pi * (ribs + 0.0) / 2))
        x = t * w / 2 * np.sin(np.clip(v2 * 1.72, 0, math.pi)) ** 0.8 * 1.04
        y = h * (v2 - 0.5) * (1 - 0.1 * t * t) + 0.035 * h * rib * v2 ** 2
        belly = np.sin(np.clip(v2 * 0.86 + 0.06, 0, 1) * math.pi) ** 0.62
        z = deep * belly * np.sqrt(np.clip(1 - (t * 0.93) ** 2, 0, 1)) * (0.88 + 0.12 * rib) + 0.05 * deep * np.sin(v2 * 17 + seed)
        return c + side * x[..., None] + up * y[..., None] + n * z[..., None]
    k.add(name, outward(sheet(at, 4 * ribs + 1, 8, 0.013)), colour, "body", fuse=False, surface="shell")
    return lambda t, v, lift=0.0: at(np.array((t + 1) / 2), np.array(v)) + n * lift


def icing(k, name, place, deep, tone=ICE, seed=0, span=0.95):
    """Ice run down from a shell's lip: a thick roll along it and tongues of uneven length."""
    rs = np.random.RandomState(seed)
    T = np.linspace(-span, span, 7)
    k.add(name, outward(tube([place(t, 0.97, -0.004) for t in T], [0.012, 0.021, 0.024, 0.025, 0.024, 0.021, 0.012], seg=8, per=2)), tone, "body", fuse=False, surface="shell")
    for i, t in enumerate(np.linspace(-0.78, 0.78, 6)):
        L = deep * rs.uniform(0.45, 1.1) * (1.25 if i % 2 else 0.7)
        k.add(f"{name}run{i}", outward(tube([place(t, 0.96, 0.002), place(t, 0.96 - L * 0.5, 0.006), place(t, max(0.96 - L, 0.1), 0.004)], [0.026, 0.0185, 0.004], seg=7, per=2)), tone, "body", fuse=False, surface="shell")


def ice_blade(k, name, p, d, L, w, face, seed, tone=ICE):
    """A ragged blade of ice that leans along d, with icicles let down from its upper edge."""
    p, d = np.array(p, float), unit(*d)
    rs = np.random.RandomState(seed)
    f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(f, d)
    out_ = s if s @ (d * (1, 1, 0)) >= 0 else -s
    P = [p - d * L * 0.15, p + d * L * 0.25, p + d * L * 0.6 + out_ * L * 0.03, p + d * L + out_ * L * 0.13]
    k.add(name, lick(P, [w, w * 0.92, w * 0.5, 0.004], f, 0.5), tone, "body", fuse=False, surface="shell")
    for i, (t, g) in enumerate(((0.12, 0.6), (0.32, 0.45), (0.5, 0.42), (0.72, 0.3))):
        q = p + d * L * t + (out_ if i % 2 else -out_) * w * 0.55
        e = unit(*(d * 0.7 + (out_ if i % 2 else -out_) * 0.75)) if i % 2 == 0 else np.array([0, 0, -1.0])
        k.add(f"{name}tooth{i}", outward(tube([q - e * 0.012, q + e * L * g * 0.24, q + e * L * g * rs.uniform(0.5, 0.65)], [w * 0.42, w * 0.3, 0.003], seg=7, per=2)), tone, "body", fuse=False, surface="shell")


class Mouth:
    """An open shell with a pearl in it, set at c and looking yaw degrees toward +X and pitch up, r its radii."""

    def __init__(self, k, tag, c, yaw, pitch, roll, r, ox, oz, pearl, where):
        self.k, self.c, self.r = k, np.array(c, float), np.array(r, float)
        a, b, g = math.radians(yaw), math.radians(-pitch), math.radians(roll)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        Ry = np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]])
        self.M = Rz @ Rx @ Ry
        R, S = self.r, self.r[0]
        def rim(t, f=1.0):
            """The mouth's edge at t round it: wide, pointed at its corners, waved like a curtain."""
            x = ox * f * np.cos(t)
            z = oz * f * np.sign(np.sin(t)) * np.abs(np.sin(t)) * (1 + 0.12 * np.cos(5 * t + 0.6)) + 0.09 * oz * np.sin(9 * t)
            return x, z
        def valve(scale, back, ridged):
            def at(u, v):
                t = 2 * math.pi * u - math.pi / 2
                x0, z0 = rim(t)
                x0, z0 = x0 / R[0], z0 / R[2]
                q0 = np.arcsin(np.clip(np.hypot(x0, z0), 0, 0.985))                       # the angle off straight ahead at the mouth
                q = q0 + v * (math.pi * back - q0)
                w = np.arctan2(z0, x0)
                lift = 1 + (0.022 * np.sin(v * 24 + 1.2 * np.sin(3 * t)) * np.clip(1 - v, 0, 1) + 0.05 * (1 - v) ** 6) * ridged
                p = np.stack([np.sin(q) * np.cos(w) * R[0], -np.cos(q) * R[1], np.sin(q) * np.sin(w) * R[2]], -1) * scale * lift[..., None]
                return p @ self.M.T + self.c
            return at
        k.add(f"valve{tag}", outward(sheet(valve(1.0, 0.94, 1), 61 if S > 0.2 else 43, 18 if S > 0.2 else 13, 0.055 * S)), ROSE, "body", fuse=False, surface="shell")
        k.add(f"lining{tag}", outward(sheet(valve(0.93, 0.95, 0), 41, 8, 0.03 * S)), LINING, "body", fuse=False, surface="shell")
        k.add(f"floor{tag}", outward(self.put(ell((0, R[1] * 0.27, 0), (R[0] * 0.84, R[1] * 0.5, R[2] * 0.84), sub=3))), DEEP, "body", fuse=False, surface="skin")
        t = np.linspace(0, 2 * math.pi, 44, endpoint=False)
        x, z = rim(t)
        y = -R[1] * np.sqrt(np.clip(1 - (x / R[0]) ** 2 - (z / R[2]) ** 2, 0.02, 1)) * 1.05
        k.add(f"lips{tag}", loop(np.stack([x * 1.04, y, z * 1.04], 1) @ self.M.T + self.c, 0.062 * S, seg=9, per=2), LIP, "body", fuse=False, surface="shell")
        self.pr = pearl
        self.pc = self.at(where)
        k.add(f"pearl{tag}", ell(self.pc, (pearl, pearl, pearl)), PEARL, "body", surface="shell")
        self.tag = tag

    def at(self, p):
        return self.c + self.M @ np.array(p, float)

    def put(self, shape):
        return np.asarray(shape[0]) @ self.M.T + self.c, shape[1]

    def out(self, d):
        """The place and normal on the shell's outside along d (its own axes)."""
        p, n = on_ell((0, 0, 0), self.r, d)
        return self.at(p), self.M @ n

    def spots(self):
        """Where the pearl's eyes go, once it is built."""
        r = []
        for s in (1, -1):
            n = self.M @ unit(0.51 * s, -1, 0.02)
            r.append((s, steady(self.k, self.pc + n * self.pr, n, self.M[:, 2]), n))
        return r


# the open eye: round above, cut flat below on a slope that falls outward, as a shy smile lifts it
SHY = [(1.0, -0.42), (0.5, -0.28), (0.0, -0.3), (-0.5, -0.5), (-0.92, -0.78), (-0.98, -0.1), (-0.72, 0.55), (-0.25, 0.92), (0.25, 0.95), (0.72, 0.6), (0.97, 0.08)]


def eye(u, v):
    c = np.tile(srgb(INK), (len(u), 1))
    c[np.hypot((u - 0.2) / 0.52, (v + 0.32) / 0.3) < 1] = srgb("#5F8FA6")
    c[np.hypot((u + 0.22) / 0.33, (v - 0.36) / 0.36) < 1] = (1, 1, 1)
    c[np.hypot((u - 0.42) / 0.15, (v + 0.08) / 0.16) < 1] = (1, 1, 1)
    return c


def add_core(k):
    zs = [0.21, 0.32, 0.45, 0.6, 0.75, 0.9, 1.03, 1.16, 1.28, 1.36]
    V, F = tube([(0.008 * math.sin(3 * i), 0.02, z) for i, z in enumerate(zs)], [girth(z) * (0.97 if z > 0.25 else 0.86) for z in zs], seg=28, per=4)
    V[:, 2] = np.maximum(V[:, 2], 0.166 + 0.02 * np.hypot(V[:, 0], V[:, 1] - 0.02))            # flat underneath
    k.add("core", (V, F), VIOLET, "body")
    rs = np.random.RandomState(2091)
    for i in range(34):                                      # the reef's own knots
        a, z = rs.uniform(-180, 180), 0.24 + 0.95 * (i / 34) ** 1.1
        r = np.interp(z, [0.2, 1.2], [0.1, 0.045]) * rs.uniform(0.75, 1.15)
        p, n = on_core(a, z)
        k.add(f"knot{i}", ell(p - n * r * 0.45, (r, r, r * 0.9), sub=3), VIOLET if i % 3 else VIOLET2, "body")
    # its feet: rose humps with blue under them, thorns for claws
    for i, (a, s, col) in enumerate(((42, 0.128, ROSE), (-44, 0.105, ROSE), (88, 0.112, VIOLET), (134, 0.12, ROSE2), (-92, 0.108, VIOLET), (-138, 0.122, ROSE2), (180, 0.1, VIOLET), (-3, 0.095, VIOLET2))):
        q = math.radians(a); e = np.array([math.sin(q), -math.cos(q), 0])
        c = np.array([0, 0.02, 0]) + e * 0.318
        k.add(f"foot{i}", ell(c + (0, 0, 0.235), (s, s, 0.066)), VIOLET, "body")
        k.add(f"hump{i}", ell(c - e * 0.01 + (0, 0, 0.3), (s * 0.95, s * 0.95, s * 0.68)), col, "body")
        for j, b in enumerate((-46, 0, 46)):
            t = q + math.radians(b)
            d = np.array([math.sin(t), -math.cos(t), -0.42])
            thorn(k, f"claw{i}_{j}", c + (d * (1, 1, 0)) * s * 0.86 + (0, 0, 0.225), d, 0.1 if b == 0 else 0.078, 0.027 if b == 0 else 0.022)
        for j, (dx, h, L) in enumerate(((-0.35, 0.36, 0.085), (0.15, 0.375, 0.115), (0.55, 0.345, 0.075))):
            side = np.array([math.cos(q), math.sin(q), 0])
            if i in (0, 1, 3, 5):
                thorn(k, f"crown{i}_{j}", c + side * s * dx + e * s * 0.15 + (0, 0, h - 0.02 * (s < 0.11)), e * 0.35 + side * dx * 0.7 + (0, 0, 1), L, 0.024)
    k.paint(lambda P: inside(P[:, 2] - 0.262 - 0.012 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 23), 0.006), VIOLET, on=["foot", "hump"])
    k.paint(lambda P: 0.6 * smoothstep(0.35, 0.16, P[:, 2]), VIOLET2, on=["core", "knot", "foot"])


def add_shells(k):
    # (degrees round toward +X, height of its middle, width, height, depth, colour, the way its lip points, ice)
    UP = (0, 0, 1)
    SHELLS = [(14, 1.335, 0.125, 0.2, 0.062, ROSE, UP, 0), (190, 1.33, 0.125, 0.19, 0.06, ROSE2, UP, 0), (100, 1.315, 0.1, 0.15, 0.05, VIOLET, UP, 0), (-85, 1.32, 0.1, 0.16, 0.05, ROSE2, UP, 0),
              (30, 1.165, 0.16, 0.18, 0.07, VIOLET, UP, 1), (-38, 1.11, 0.15, 0.2, 0.066, ROSE, (0.35, 0, 1), 0), (112, 1.15, 0.16, 0.18, 0.068, ROSE, UP, 0), (175, 1.16, 0.165, 0.18, 0.07, VIOLET, UP, 1), (-112, 1.13, 0.16, 0.19, 0.068, VIOLET, UP, 1),
              (-30, 0.925, 0.215, 0.27, 0.085, ROSE, UP, 1), (28, 1.02, 0.2, 0.21, 0.08, VIOLET, UP, 1), (92, 0.985, 0.2, 0.22, 0.08, VIOLET, UP, 1), (150, 0.97, 0.2, 0.22, 0.085, ROSE2, UP, 0), (207, 0.96, 0.215, 0.23, 0.085, VIOLET, UP, 0), (-95, 0.94, 0.2, 0.23, 0.08, VIOLET2, UP, 0),
              (74, 0.66, 0.24, 0.29, 0.1, VIOLET, UP, 0), (122, 0.7, 0.25, 0.27, 0.1, ROSE, UP, 1), (172, 0.69, 0.25, 0.27, 0.1, VIOLET2, UP, 0), (222, 0.68, 0.25, 0.27, 0.1, ROSE, UP, 1), (-84, 0.66, 0.24, 0.28, 0.095, VIOLET, UP, 1),
              (4, 0.315, 0.225, 0.2, 0.085, PALE, (0.25, 0, 1), 0), (-22, 0.335, 0.17, 0.215, 0.075, PALE, (-0.75, 0, 1), 0), (98, 0.43, 0.25, 0.27, 0.095, ROSE, UP, 0), (152, 0.42, 0.27, 0.28, 0.1, VIOLET, UP, 0), (196, 0.41, 0.31, 0.32, 0.115, ROSE, UP, 1), (238, 0.42, 0.26, 0.28, 0.1, VIOLET, UP, 0),
              (-76, 0.43, 0.22, 0.25, 0.09, ROSE2, UP, 0)]
    for i, (a, z, w, h, deep, col, up, ice) in enumerate(SHELLS):
        if 0.36 < z < 1.3 and i > 7:                          # no two neighbours level: the reef has no storeys
            z += (0.045, -0.03, 0.015, -0.045, 0.03)[i % 5]
        p, n = on_core(a, z, lean=0.38 if z > 0.3 else 0.2, lift=-0.012 if z > 0.36 else 0.07)
        place = scallop(k, f"shell{i}", p, n, up, w, h, deep, col, ribs=5 if w < 0.2 else 7, seed=i)
        if ice:
            icing(k, f"icing{i}", place, (0.55, 0.3, 0.75)[i % 3], ICE if i % 3 else ICE2, seed=i)


def add_ice(k):
    face = (0.52, -0.85, 0.0)
    for i, (a, z, out_, L, w, lean) in enumerate(((66, 0.43, 0.03, 0.3, 0.066, 0.42), (98, 0.31, 0.06, 0.2, 0.05, 0.6), (-62, 0.42, 0.035, 0.26, 0.058, 0.5), (-84, 0.33, 0.05, 0.19, 0.047, 0.7), (40, 0.5, 0.0, 0.2, 0.05, 0.3), (-72, 0.79, 0.0, 0.19, 0.045, 0.6),
                                                      (58, 1.07, 0.03, 0.17, 0.042, 0.75), (128, 0.5, 0.05, 0.22, 0.052, 0.5), (218, 0.5, 0.05, 0.24, 0.055, 0.5), (-112, 1.0, 0.03, 0.16, 0.042, 0.8), (160, 0.88, 0.03, 0.17, 0.042, 0.7))):
        p, n = on_core(a, z, lean=0, lift=out_)
        ice_blade(k, f"blade{i}", p, n * lean + (0, 0, 1), L, w, face, 30 + i, ICE if i % 2 == 0 else ICE2)


def add_thorns(k, big, small):
    for i, (x, z, y, L, r) in enumerate(((-0.72, 0.62, -0.45, 0.115, 0.034), (-0.2, 1.0, -0.42, 0.15, 0.042), (0.34, 0.96, -0.4, 0.135, 0.036), (0.86, 0.5, -0.4, 0.09, 0.028), (-1.0, 0.18, -0.35, 0.08, 0.026), (0.05, 0.9, 0.2, 0.11, 0.034), (0.55, -0.85, -0.5, 0.07, 0.026), (-0.45, -0.88, -0.5, 0.06, 0.024))):
        p, n = big.out((x, y, z))
        thorn(k, f"bigthorn{i}", p, n + (0, 0, 0.35 * (z > 0)), L, r, sunk=0.1)
    for i, (x, z, y, L, r) in enumerate(((-0.55, 0.8, -0.3, 0.06, 0.021), (0.05, 1.0, -0.3, 0.08, 0.025), (0.6, 0.78, -0.3, 0.062, 0.021))):
        p, n = small.out((x, y, z))
        thorn(k, f"smallthorn{i}", p, n + (0, 0, 0.4), L, r, sunk=0.1)
    for i, (a, z, L) in enumerate(((20, 1.42, 0.06), (-60, 1.4, 0.05), (150, 1.41, 0.055), (62, 1.2, 0.1), (-66, 1.19, 0.09), (-20, 1.23, 0.07), (140, 1.24, 0.08), (-140, 1.22, 0.085), (60, 1.13, 0.07), (-60, 1.02, 0.1), (-6, 1.06, 0.1), (5, 0.93, 0.085), (120, 1.08, 0.09), (190, 1.07, 0.1), (240, 1.04, 0.09),
                                      (106, 0.86, 0.09), (145, 0.83, 0.12), (195, 0.82, 0.11), (250, 0.83, 0.11), (-105, 0.8, 0.1), (100, 0.57, 0.12), (150, 0.57, 0.12), (175, 0.55, 0.1), (212, 0.56, 0.12), (-105, 0.55, 0.12), (-68, 0.56, 0.1))):
        p, n = on_core(a, z, lean=0.55, lift=0.035 if z < 1.3 else 0.02)
        thorn(k, f"thorn{i}", p, n, L, L * 0.27)
    for i, (x, z, y, r) in enumerate(((0.2, -0.95, -0.55, 0.018), (-0.75, 0.55, 0.0, 0.02))):
        barnacle(k, f"bigbarn{i}", *big.out((x, y, z)), r)
    p, n = small.out((-0.85, -0.3, 0.45)); barnacle(k, "smallbarn", p, n, 0.015)
    for i, (a, z, r, o) in enumerate(((-26, 0.88, 0.022, 0.08), (62, 1.0, 0.021, 0.05), (66, 0.71, 0.024, 0.09), (80, 0.75, 0.019, 0.09), (84, 0.66, 0.026, 0.09), (176, 0.55, 0.026, 0.05), (166, 0.51, 0.022, 0.06), (184, 0.49, 0.024, 0.06), (120, 0.68, 0.022, 0.09), (215, 0.66, 0.022, 0.09), (150, 0.95, 0.019, 0.08), (-90, 0.64, 0.022, 0.09), (195, 0.42, 0.021, 0.11))):
        p, n = on_core(a, z, lift=o - 0.012)
        barnacle(k, f"barn{i}", p, n, r)
def clamspire(src, out):
    k = Kit(src, coat="shell")
    add_core(k)
    big = Mouth(k, "big", (-0.045, -0.24, 0.62), 17, 0, -3, (0.245, 0.215, 0.205), 0.212, 0.125, 0.116, (0.0, -0.075, -0.006))
    small = Mouth(k, "small", (0.185, -0.12, 0.865), 42, 0, 8, (0.125, 0.118, 0.1), 0.108, 0.06, 0.062, (0.0, -0.036, -0.004))
    add_shells(k)
    add_ice(k)
    add_thorns(k, big, small)
    for m in (big, small):                                                               # the light on each pearl, and the small one's smile
        for i, (d, r) in enumerate((((-0.32, -0.75, 0.62), 0.26), ((0.02, -0.72, 0.72), 0.09))):
            n = m.M @ unit(*d)
            k.decal(m.pc + n * m.pr, n, (m.pr * r, m.pr * r * 0.72), SHEEN, eps=0.0035, rings=6, segs=28)
    n = small.M @ unit(0, -1, -0.32)
    k.decal(small.pc + n * small.pr, n, (0.012, 0.0075), INK, eps=0.0035, rings=6, segs=28, outline=polygon([(-1, 0.5), (-0.5, -0.35), (0, -0.65), (0.5, -0.35), (1, 0.5), (0.45, 0.2), (0, 0.05), (-0.45, 0.2)]))
    k.build(voxel=0.012, smooth=4, band=0.008)

    places = [(m, *s, w) for m, w in ((big, 0.0345), (small, 0.0195)) for s in m.spots()]
    CI, CP = srgb(INK), srgb(PEARL)
    def eyes(state):
        shown = state in ("Open", "Fierce")
        for m, s, p, n, w in places:
            up = m.M[:, 2]
            o = polygon([(s * u, v) for u, v in (SHY[::-1] if s > 0 else SHY)])
            if shown:
                k.decal(p, n, (w * 1.15, w * 1.16), HALO, up=up, eps=0.0035, rings=8, segs=56, outline=o)
            look = eye_look(state, eye, CP, CI if shown else srgb("#D3EDF2"), line=0.18)
            k.decal(p, n, (w, w * 1.05) if shown else (w * 1.15, w), look if s > 0 else (lambda u, v, f=look: f(-u, v)), up=up, eps=0.0055, rings=20, segs=56, outline=o if shown else None)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    clamspire(*args())
