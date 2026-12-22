# Palmagus (No. 2103 of our own, grown from Exeggutor) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/palmagus.py -- <the export's Palmagus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2103-Palmagus.jpg): Exeggutor grown into a grove. Two trunks twisted
# like rope part from one stump that walks on five great roots, each holding up a crown of feathered fronds, green and
# teal and dusk purple, with three coconuts in it whose leaf-browed faces have three tempers; a seventh head, an old one,
# bald and bearded, grows low in the fork. All their eyes are lit lilac, and so are the scrolls written on the bark.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, cord, srgb, inside, unit, axes, polygon, eye_look, spline, outward, sibling, args

lick, surface_of = sibling("kirinine").lick, sibling("kirinine").surface_of
steady = sibling("tripluma").steady

BARK, BARK2, BARK3, MOSS, NAIL = "#7F795F", "#686150", "#938D6F", "#5F7F30", "#A29A7C"
NUT, NUT2, OLD, BEARD, BEARD2 = "#93714A", "#7A5B3A", "#8C7048", "#A07F55", "#7C5C39"
GREEN, TEAL, NAVY, PLUM, MAUVE, LEAF = "#43905A", "#2F8074", "#2C5E58", "#74506F", "#8A6C86", "#56A046"
LILAC, GLOW, CORE, VIOLET, INK, GRAIN = "#A468D2", "#B07ADA", "#FFF2FF", "#8E57BE", "#2E1B2E", "#4B4435"

CX, CY, CZ = 0.265, 0.0, 0.875                                        # a crown's middle, on +X
VOXEL, SMOOTH = 0.0094, 3


# ---- the wood ---------------------------------------------------------------------------------------------------------
def root(k, name, pts, radii, bone, yaw, toes=3):
    """A root that is a leg: thick at the stump, bent, and spread at its end into blunt toes."""
    k.add(name, tube(pts, radii), BARK, bone)
    e = np.array(pts[-1], float)
    for i, a in enumerate(np.linspace(-34, 34, toes)):
        q = math.radians(yaw + a); d = np.array([math.sin(q), -math.cos(q), 0]); r = radii[-1]
        b = e * (1, 1, 0) + d * r * 0.45 + (0, 0, r * 0.52)
        k.add(f"{name}toe{i}", tube([b, b + d * r * 0.65, b + d * r * 1.12 - (0, 0, r * 0.08)], [r * 0.52, r * 0.46, r * 0.36]), BARK3, bone)
        t = b + d * r * 1.3 - (0, 0, r * 0.02)
        k.add(f"{name}nail{i}", outward(ell(t + d * r * 0.1, (r * 0.22, r * 0.34, r * 0.19), rot=(0, 0, yaw + a), sub=2)), NAIL, bone, fuse=False, surface="shell")


TRUNK = ((0.052, 0.02, 0.3), (0.105, 0.02, 0.43), (0.168, 0.014, 0.56), (0.224, 0.008, 0.7), (0.256, 0.004, 0.83), (0.265, 0.002, 0.9))


def add_wood(k):
    k.add("stump", ell((0, 0.015, 0.245), (0.142, 0.118, 0.115)), BARK, "body")
    k.add("fork", ell((0, 0.02, 0.35), (0.12, 0.085, 0.09)), BARK, "body")
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        P = [np.array(p) * m for p in TRUNK]
        R = [0.098, 0.083, 0.069, 0.06, 0.055, 0.052]
        k.add(f"trunk{side}", tube(P, [r * 0.86 for r in R]), BARK2, f"trunk{side}")
        for j, c in enumerate(cord(P, R, strands=3, turns=1.15 * s, seg=12)):
            k.add(f"strand{side}{j}", c, (BARK, BARK3, BARK2)[j], f"trunk{side}")
        # the ridges of the stump, running from each root up into the trunk over it
        for j, (a, b, c, r) in enumerate((((0.1, -0.075, 0.2), (0.085, -0.085, 0.3), (0.115, -0.06, 0.42), 0.032), ((0.135, 0.03, 0.2), (0.115, 0.045, 0.32), (0.14, 0.035, 0.46), 0.034), ((0.06, 0.105, 0.2), (0.05, 0.1, 0.31), (0.1, 0.08, 0.42), 0.032))):
            k.add(f"ridge{side}{j}", tube([np.array(q) * m for q in (a, b, c)], [r, r * 0.95, r * 0.5]), (BARK3, BARK2, BARK)[j], "body")
        root(k, f"side{side}", [np.array(q) * m for q in ((0.08, 0.0, 0.22), (0.165, -0.022, 0.195), (0.218, -0.045, 0.12), (0.245, -0.06, 0.05))], [0.082, 0.066, 0.055, 0.056], f"leg{side}", 48 * s)
        root(k, f"back{side}", [np.array(q) * m for q in ((0.05, 0.07, 0.2), (0.1, 0.135, 0.155), (0.128, 0.172, 0.095), (0.135, 0.185, 0.046))], [0.074, 0.06, 0.05, 0.05], f"leg{side}", 152 * s)
    root(k, "front", [(0.035, -0.06, 0.225), (0.052, -0.13, 0.185), (0.06, -0.175, 0.11), (0.062, -0.195, 0.05)], [0.078, 0.063, 0.055, 0.057], "body", 12)
    # moss in the creases, on the shoulders of the roots and up the trunks
    blobs = [((0.205, -0.03, 0.2), 0.05), ((-0.2, -0.03, 0.205), 0.052), ((-0.105, -0.05, 0.27), 0.045), ((0.14, -0.02, 0.3), 0.04), ((0.065, 0.02, 0.44), 0.05), ((-0.07, 0.01, 0.45), 0.052),
             ((-0.18, -0.03, 0.62), 0.036), ((0.2, -0.045, 0.7), 0.034), ((0.0, 0.11, 0.3), 0.06), ((0.11, 0.16, 0.18), 0.045), ((-0.12, 0.06, 0.4), 0.045), ((-0.235, 0.05, 0.76), 0.036), ((0.05, -0.15, 0.24), 0.034)]
    def moss(P):
        w = 0.013 * (np.sin(P[:, 0] * 95 + P[:, 2] * 40) + np.sin(P[:, 2] * 110 - P[:, 1] * 60) * 0.8)
        d = np.min([np.linalg.norm((P - c) * (1, 1, 0.8), axis=1) - r for c, r in blobs], axis=0)
        return inside(d + w, 0.005)
    k.paint(moss, MOSS, on=["stump", "fork", "trunk", "strand", "ridge", "side", "back", "front"])


def rune(k, tree, name, c, n, R, turns, bone, r=0.0062, start=0.0, dash=None):
    """A scroll of light written on the bark: a spiral (or, with dash, a short stroke) let down onto the surface along n."""
    c, n = np.array(c, float), unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
    if dash is None:
        t = np.linspace(0, 1, int(turns * 13) + 1); a = start + 2 * math.pi * turns * t; q = R * (0.14 + 0.86 * t)
        S = np.stack([q * np.cos(a), q * np.sin(a)], 1)
    else:
        S = np.array([(dash[0] * w, dash[1] * w) for w in np.linspace(-1, 1, 6)]) * R
    P = []
    for u, w in S:
        h = tree.ray_cast(Vector(c + n * 0.3 + x * u + y * w), Vector(-n))
        if h[0] is not None and np.linalg.norm(np.array(h[0]) - c) < 0.09:
            P.append(np.array(h[0]) + np.array(h[1]) * 0.001)
    if len(P) > 3:
        g = np.minimum(1, np.minimum(np.arange(len(P)) + 1.6, len(P) - np.arange(len(P)) + 0.2) / 3.0)
        k.add(name, outward(tube(P, r * g, seg=8, per=2)), GLOW, bone, fuse=False, glow=LILAC)


def grain(k, tree, name, pts, ways, r, bone):
    """A dark line of the wood's grain let down onto the surface: each point looked for from outside, against its way."""
    P = []
    for p, o in zip(pts, ways):
        o = unit(*o); h = tree.ray_cast(Vector(np.array(p) + o * 0.16), Vector(-o))
        if h[0] is not None and np.linalg.norm(np.array(h[0]) - p) < 0.12:
            q = np.array(h[0]) - o * r * 0.15
            if P and np.linalg.norm(q - P[-1]) > 0.052:                                 # it has slipped onto another limb
                if len(P) > 4:
                    break
                P = []
            P.append(q)
    if len(P) > 4:
        g = np.minimum(1, np.minimum(np.arange(len(P)) + 0.6, len(P) - np.arange(len(P)) - 0.4) / 3.0)
        k.add(name, outward(tube(P, r * g, seg=6, per=2)), GRAIN, bone, fuse=False)


def add_runes(k):
    tree = surface_of(k, VOXEL, SMOOTH)
    n = 0
    for s, side in ((1, "R"), (-1, "L")):                                             # the twist of the trunks, and lines down the stump and the roots
        P = spline([np.array(p) * (s, 1, 1) for p in TRUNK], n=26)
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        A = np.cross(T, (0, 1.0, 0)); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A)
        for j in range(4):
            a = 2 * math.pi * (1.35 * s * np.linspace(0, 1, 26) + j / 4) + 0.5
            o = np.cos(a)[:, None] * A + np.sin(a)[:, None] * B
            grain(k, tree, f"twist{side}{j}", P[7 - j % 2:-1], o[7 - j % 2:-1], 0.0056, f"trunk{side}")
        for j, (a, b, c, way, bone) in enumerate((((0.1, 0, 0.36), (0.1, 0, 0.27), (0.12, 0, 0.18), (0.35, -1, 0), "body"), ((0.03, 0, 0.3), (0.035, 0, 0.24), (0.02, 0, 0.17), (0.1, 1, 0), "body"), ((0.085, 0, 0.42), (0.09, 0, 0.33), (0.075, 0, 0.23), (0.3, 1, 0), "body"),
                                                 ((0.15, -0.03, 0.2), (0.205, -0.045, 0.14), (0.225, -0.055, 0.08), (0.2, -1, 0.35), f"leg{side}"), ((0.17, -0.02, 0.2), (0.215, -0.035, 0.13), (0.24, -0.04, 0.07), (1, 0.35, 0.3), f"leg{side}"))):
            L = spline([np.array(q) * (s, 1, 1) for q in (a, b, c)], n=9)
            grain(k, tree, f"line{side}{j}", L, [np.array(way) * (s, 1, 1)] * 9, 0.005, bone)
    for c, d, R, turns, bone in (((-0.125, -0.06, 0.435), (-0.25, -1, 0.05), 0.036, 1.7, "trunkL"), ((0.135, -0.055, 0.47), (0.3, -1, 0), 0.036, 1.7, "trunkR"), ((0.066, -0.19, 0.115), (0.3, -1, 0.3), 0.03, 1.6, "body"),
                                 ((-0.215, -0.09, 0.14), (-0.45, -1, 0.2), 0.03, 1.6, "legL"), ((0.12, 0.09, 0.44), (0.3, 1, 0), 0.038, 1.7, "trunkR"), ((-0.13, 0.09, 0.47), (-0.3, 1, 0), 0.038, 1.7, "trunkL"),
                                 ((0.0, 0.13, 0.25), (0.1, 1, 0.1), 0.036, 1.7, "body"), ((-0.205, -0.045, 0.65), (0, -1, 0), 0.024, 1.4, "trunkL")):
        rune(k, tree, f"rune{n}", c, d, R, turns, bone, start=1.1 * n); n += 1
    for c, d, R, dash, bone in (((-0.19, -0.06, 0.555), (0, -1, 0), 0.026, (0.7, 1), "trunkL"), ((0.19, -0.06, 0.59), (0.2, -1, 0), 0.028, (0.9, 0.7), "trunkR"), ((0.235, -0.05, 0.76), (0.2, -1, 0), 0.022, (0.9, 0.6), "trunkR"),
                                ((0.1, -0.1, 0.27), (0.5, -1, 0), 0.03, (0.15, 1), "body"), ((-0.24, -0.05, 0.75), (0, -1, 0), 0.022, (-0.4, 1), "trunkL"), ((0.215, 0.06, 0.66), (0.2, 1, 0), 0.026, (-0.6, 1), "trunkR"), ((-0.2, 0.065, 0.62), (0, 1, 0), 0.026, (0.6, 1), "trunkL")):
        rune(k, tree, f"rune{n}", c, d, R, 0, bone, r=0.0075, dash=dash); n += 1


# ---- the fronds -------------------------------------------------------------------------------------------------------
def frond(k, name, base, az, L, w, rise, drop, colour, bone, face=(0, -0.82, 0.57)):
    """A feathered frond from base toward az (0 the front, + toward +X): it climbs by rise and falls by drop along its
    length, its two edges cut into barbs that point to its end, folded a little along its rib."""
    q = math.radians(az); h = np.array([math.sin(q), -math.cos(q), 0]); base = np.array(base, float)
    t = np.linspace(0, 1, 31)
    line = base + h * (L * (t - 0.16 * t ** 3))[:, None] + np.array([0, 0, 1.0]) * (L * (rise * (2.0 * t - 1.1 * t * t) - drop * t ** 2.6))[:, None]
    T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    f = np.array(face); W = np.cross(T, f); W /= np.linalg.norm(W, axis=1, keepdims=True)
    N = np.cross(W, T); N[(N @ f) < 0] *= -1
    half = w * np.clip(t / 0.2, 0.16, 1) ** 0.8 * np.clip(1.002 - t, 0.0005, 1) ** 0.5
    saw = 1 - 0.46 * ((t * 7.5) % 1.0) * (t > 0.1)                                    # each barb runs out, then the edge cuts back in
    def at(u, v):
        i = np.rint(u * 30).astype(int); z = (v - 0.5) * 2
        wide = half[i] * np.where(np.abs(z) > 0.9, saw[i], 1.0) * z
        lag = 0.045 * L * np.abs(z) * (1 - t[i])                                        # the barbs sweep toward the end
        return line[i] + W[i] * wide[..., None] - N[i] * (np.abs(wide) * 0.32)[..., None] + T[i] * lag[..., None]
    k.add(name, outward(sheet(at, 31, 5, 0.011)), colour, bone, fuse=False, surface="leaf")
    rib = line + N * 0.004
    k.add(name + "rib", outward(tube(rib[::5], [0.0095, 0.009, 0.0078, 0.0066, 0.0054, 0.0042, 0.0025], seg=6, per=2)), {GREEN: "#6FB070", TEAL: "#4FA092", NAVY: "#3F7C72", PLUM: "#94708E", MAUVE: "#A98CA4"}[colour], bone, fuse=False, surface="leaf")


FRONDS = [  # azimuth, length, half width, rise, drop, colour, tier (2 the top, 1 the ring, 0 those that hang behind the nuts)
    (-34, 0.25, 0.07, 1.1, 0.55, GREEN, 2), (38, 0.25, 0.07, 1.05, 0.5, TEAL, 2), (90, 0.35, 0.073, 0.72, 0.5, GREEN, 2), (-88, 0.35, 0.073, 0.74, 0.5, TEAL, 2), (178, 0.3, 0.07, 1.0, 0.5, MAUVE, 2),
    (-84, 0.37, 0.075, 0.4, 0.74, GREEN, 1), (86, 0.37, 0.075, 0.42, 0.74, GREEN, 1), (112, 0.37, 0.075, 0.32, 0.8, PLUM, 1), (-112, 0.37, 0.075, 0.32, 0.8, MAUVE, 1), (146, 0.34, 0.074, 0.42, 0.75, TEAL, 1), (-144, 0.34, 0.074, 0.4, 0.75, GREEN, 1), (180, 0.3, 0.072, 0.2, 0.85, NAVY, 1),
    (80, 0.28, 0.068, -0.3, 0.9, TEAL, 0), (-80, 0.28, 0.068, -0.3, 0.9, NAVY, 0), (126, 0.25, 0.066, -0.5, 0.95, PLUM, 0), (-130, 0.25, 0.066, -0.5, 0.95, PLUM, 0), (172, 0.2, 0.064, -0.7, 1.1, GREEN, 0),
]


def add_fronds(k):
    for s, side in ((1, "R"), (-1, "L")):
        c = np.array([CX * s, CY, CZ])
        k.add(f"hub{side}", ell(c + (0, 0.03, 0.095), (0.05, 0.048, 0.056)), NAVY, f"crown{side}", surface="leaf")
        for i, (a, L, w, rise, drop, col, tier) in enumerate(FRONDS):
            if side == "L":                                                           # the other crown is no mirror: its colours run on by one
                col = {GREEN: TEAL, TEAL: GREEN, NAVY: PLUM, PLUM: NAVY, MAUVE: PLUM}[col] if i % 2 else col
            base = c + ((0, 0.03, 0.135), (0, 0.035, 0.105), (0, 0.045, 0.045))[2 - tier]
            frond(k, f"frond{side}{i}", base, a * s, L * (1 + 0.05 * ((i * 5) % 3 - 1)), w, rise, drop, col, f"leaves{side}" if tier else f"crown{side}")


# ---- the heads ---------------------------------------------------------------------------------------------------------
WIDE = [(-1.0, -0.12), (-0.62, 0.5), (0.05, 0.82), (0.7, 0.66), (1.0, 0.12), (0.7, -0.6), (0.05, -0.9), (-0.62, -0.68)]
SLY = [(-1.0, -0.55), (-0.45, 0.02), (0.15, 0.42), (0.75, 0.74), (1.0, 0.45), (0.8, -0.35), (0.25, -0.85), (-0.45, -0.88)]
WEARY = [(-1.0, -0.05), (-0.5, 0.38), (0.1, 0.42), (0.65, 0.12), (1.0, -0.32), (0.55, -0.66), (0.0, -0.76), (-0.6, -0.55)]


def lit(u, v):
    """An eye of light: white at its heart, lilac toward its edge."""
    r = np.hypot((u + 0.02) / 1.0, (v + 0.06) / 0.86)
    c = np.tile(srgb("#B777E4"), (len(u), 1))
    c[r < 0.74] = srgb("#E6B8FC")
    c[r < 0.46] = srgb(CORE)
    return c


class Nut:
    """A coconut with a face: c its middle, r its radius, yaw toward +X and pitch up (degrees) the way it looks."""

    def __init__(self, k, tag, bone, c, r, yaw, pitch, shape, mouth, colour=NUT, tall=1.06):
        self.k, self.tag, self.bone, self.c, self.r, self.shape, self.colour = k, tag, bone, np.array(c, float), r, shape, colour
        self.R = np.array([r, r * 0.97, r * tall])
        a, b = math.radians(yaw), math.radians(-pitch)
        self.M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        k.add(f"nut{tag}", ell(self.c, self.R), colour, bone, surface="shell")
        self.eyes = []
        mx, mz, w, h, pts = mouth
        p, n = self.at(mx, mz)
        k.decal(p, n, (w * r * 1.16, h * r * 1.2), INK, up=self.up, eps=0.003, outline=polygon(pts), rings=6, segs=64)
        if h > 0.09:
            k.decal(p, n, (w * r * 0.86, h * r * 0.74), VIOLET, up=self.up, eps=0.0045, outline=polygon(pts), rings=6, segs=64)

    @property
    def up(self):
        return self.M[:, 2]

    def at(self, x, z, lift=0.0, straight=0.45):
        """The point of its face at x across and z up (shares of its radius), and a way to cast at it that keeps clear of
        whatever hangs beside it (between the surface's own normal and the way the face looks)."""
        d = self.M @ np.array([x, -math.sqrt(max(1 - x * x - z * z, 0.01)), z])
        q = d / math.sqrt(((d / self.R) ** 2).sum())
        n = unit(*(d * (1 - straight) - self.M[:, 1] * straight))
        return self.c + q + unit(*(q / self.R ** 2)) * lift, n

    def brows(self, tilt, z=0.5, x=0.36, L=0.62, colour=LEAF):
        """Two sprigs of leaf over the eyes, each a long blade with a shorter one behind it."""
        for s in (1, -1):
            for j, (g, dz, dw) in enumerate(((1.0, 0.0, 0.0), (0.66, 0.15, 0.17))):
                X = [x - L * 0.42 * g + dw, x - L * 0.1 * g + dw, x + L * 0.26 * g + dw, x + L * 0.58 * g + dw]
                P = [self.at(s * min(u, 0.93), z + dz + tilt * (u - x) + 0.05 * math.sin(3 * (u - x)), lift=0.006 + 0.012 * i / 3)[0] for i, u in enumerate(X)]
                self.k.add(f"brow{self.tag}{s}{j}", lick(P, [self.r * 0.09, self.r * 0.165, self.r * 0.13, 0.0015], self.at(s * x, z)[1], 0.5), colour if j == 0 else "#46883C", self.bone, fuse=False, surface="leaf")

    def lay(self, state, ex=0.42, ez=0.1, half=(0.33, 0.255)):
        k, shown = self.k, state in ("Open", "Fierce")
        if not self.eyes:
            for s in (1, -1):
                p, n = self.at(ex * s, ez)
                self.eyes.append((s, steady(k, p, n, self.up, reach=0.0026), n))
        f = eye_look(state, lit, srgb(self.colour), srgb(INK), line=0.2)
        for s, p, n in self.eyes:
            o = polygon([(s * u, v) for u, v in self.shape][::s])
            h = np.array(half) * self.r
            if shown:
                k.decal(p, n, h * (1.24, 1.32), INK, up=self.up, eps=0.0035, rings=8, segs=48, outline=o)
            k.decal(p, n, h if shown else h * 1.1, f if s > 0 else (lambda u, v: f(-u, v)), up=self.up, eps=0.0055, rings=14, segs=48, outline=o if shown else None)


GRIN = [(-1, 0.5), (-0.3, 0.05), (0.4, 0.2), (1, 0.95), (0.75, -0.1), (0.2, -0.85), (-0.45, -0.7)]
FLAT = [(-1, -0.4), (-0.4, 0.5), (0.4, 0.7), (1, 0.2), (0.4, -0.5), (-0.4, -0.7)]
SMILE = [(-1, 0.95), (-0.45, 0.4), (0, 0.3), (0.45, 0.4), (1, 0.95), (0.68, -0.1), (0.3, -0.6), (0, -0.75), (-0.3, -0.6), (-0.68, -0.1)]


def add_heads(k):
    N = []
    for s, side, table in ((-1, "L", (((-0.152, -0.066, 0.84), 0.08, -10, -4, SLY, (0.12, -0.42, 0.34, 0.17, GRIN), 0.42), ((0.012, -0.094, 0.892), 0.088, 6, 0, WIDE, (0.04, -0.48, 0.24, 0.095, FLAT), 0.3), ((0.14, -0.05, 0.925), 0.079, 22, 0, SLY, (0.05, -0.42, 0.36, 0.16, GRIN), 0.4))),
                           (1, "R", (((-0.148, -0.064, 0.915), 0.08, -6, 0, WIDE, (0.0, -0.46, 0.2, 0.08, FLAT), -0.12), ((0.012, -0.094, 0.892), 0.09, 10, 0, SLY, (0.0, -0.44, 0.42, 0.12, SMILE), 0.55), ((0.146, -0.052, 0.842), 0.08, 26, -4, SLY, (0.08, -0.42, 0.36, 0.15, GRIN), 0.36)))):
        for i, (o, r, yaw, pitch, shape, mouth, tilt) in enumerate(table):
            h = Nut(k, f"{side}{i}", f"crown{side}", np.array([CX * s, CY, CZ - 0.0]) + np.array(o) - (0, 0, CZ), r, yaw, pitch, shape, mouth)
            h.brows(tilt)
            N.append(h)
    # the old one in the fork: bald, weary, his brows and his beard grown long
    h = Nut(k, "old", "body", (0.0, -0.118, 0.405), 0.085, 8, 0, WEARY, (0.0, -0.4, 0.12, 0.04, FLAT), colour=OLD, tall=1.16)
    N.append(h)
    for s in (1, -1):
        P = [h.at(s * x, z, lift=l)[0] for x, z, l in ((0.1, 0.42, 0.005), (0.36, 0.5, 0.012), (0.66, 0.42, 0.014), (0.88, 0.2, 0.02))]
        k.add(f"oldbrow{s}", lick(P, [0.0105, 0.0165, 0.013, 0.002], h.at(0.3 * s, 0.45)[1], 0.7), BEARD, "body", fuse=False)
        P = [h.at(s * x, z, lift=l)[0] for x, z, l in ((0.02, -0.2, 0.006), (0.3, -0.33, 0.014), (0.52, -0.56, 0.016), (0.62, -0.84, 0.014))]
        k.add(f"tache{s}", lick(P, [0.0125, 0.0175, 0.0135, 0.002], h.at(0.3 * s, -0.3)[1], 0.7), BEARD, "body", fuse=False)
    k.add("oldnose", ell(h.at(0, -0.06)[0] + h.M @ np.array([0, -0.003, 0]), (0.013, 0.014, 0.024)), OLD, "body", surface="shell")
    for i, (x, z, L, w, lift) in enumerate(((0.74, -0.18, 0.09, 0.0175, 0), (-0.74, -0.18, 0.09, 0.0175, 0), (0.62, -0.42, 0.115, 0.019, 0.003), (-0.62, -0.42, 0.115, 0.019, 0.003), (0.42, -0.56, 0.135, 0.02, 0.005), (-0.42, -0.56, 0.135, 0.02, 0.005),
                                            (0.2, -0.64, 0.155, 0.0205, 0.008), (-0.2, -0.64, 0.155, 0.0205, 0.008), (0.0, -0.66, 0.18, 0.021, 0.012))):
        b = h.at(x, z, lift=lift - 0.004)[0]
        d = h.M @ unit(x * 0.35, -0.06, -1); f = h.M @ unit(x * 0.8, -1, 0)
        k.add(f"beard{i}", lick([b, b + d * L * 0.3 + f * 0.006, b + d * L * 0.65 + f * 0.005, b + d * L * 0.88 - f * 0.002, b + d * L], [w * 0.8, w, w * 0.8, w * 0.42, 0.002], f, 0.7), BEARD if i % 3 else BEARD2, "body", fuse=False)
    return N


def palmagus(src, out):
    k = Kit(src, coat="skin")
    add_wood(k)
    heads = add_heads(k)
    add_runes(k)
    add_fronds(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.04)
    def lay(state):
        for h in heads:
            if h.tag == "old":
                h.lay(state, ex=0.4, ez=0.12, half=(0.3, 0.2))
            else:
                h.lay(state)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    palmagus(*args())
