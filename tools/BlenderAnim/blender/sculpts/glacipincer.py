# Glacipincer (No. 2740 of our own, grown from Crabominable) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glacipincer.py -- <the export's Glacipincer.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2740-Glacipincer.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Crabominable grown into a yeti of a crab. Its fists have become gauntlets of blue
# ice as large as its head, hung with icicles; a white mane falls from crown to breast round a scowling face, two eyes lit
# ice blue in the dark under white brows, a small grey beak between two hooked jaws, two feelers of ice; on its back a
# shell of frost set with spikes; six furred legs with a plate of ice at each knee and a claw of it below.
# Everything is measured in the model's own height. `iced` (a rock of ice whose edges catch the light) is worth taking.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, tri, sibling, args

te = sibling("terrakhan")
cb, Bird, ramp, cutout, lick, tone, Fur, so = te.cb, te.Bird, te.ramp, te.cutout, te.lick, te.tone, te.Fur, te.so
Sheet = te.Sheet
ins = sibling("inspectoose")
eyes_of, tips = ins.eyes_of, ins.tips

FUR, FURSH, FURDK, FURLT = "#C8D1E0", "#A3AFC5", "#8592AA", "#D3DAEA"
HIDE = "#7F8BA0"
ICE, SHELL, PALE = ("#4F9ABF", "#7FC4DD", "#2F6E95"), ("#8FC2D8", "#BFE0EC", "#6699B6"), ("#93C4D8", "#C2E2EE", "#6A9CB6")
EDGE, EDGE2 = "#A5DBEA", "#C6E6F0"
BEAK, HOOK, LIT, INK = ("#8D9699", "#B5BCBC", "#5D666C"), ("#8FA9B4", "#BFD2D8", "#5C7783"), "#5FE6F2", "#152029"
Q = 1 / 485
S = Sheet(770, 628, Q, -1)


# --- ice ---------------------------------------------------------------------------------------------------------------
def iced(P, tones, edge, inset=0.2, merge=14.0, wide=0.012):
    """The hull of some points as a block of ice: every face its own tone within a bright bevel along its edges."""
    V, F = hull(P, merge=merge); A, G, C = [], [], []; base = tone(V, F, tones); e = srgb(edge)
    for f in F:
        q = V[f]; c = q.mean(0); r = np.linalg.norm(q - c, axis=1).mean(); g = max(1 - wide / max(r, 1e-6), 1 - inset * 2); k = len(f); n = len(A)
        A += list(q) + list(q) + list(c + (q - c) * g) + list(c + (q - c) * g)
        for i in range(k):
            j = (i + 1) % k; G.append([n + i, n + j, n + 2 * k + j, n + 2 * k + i])
        G.append([n + 3 * k + i for i in range(k)]); m = base[f].mean(0); C += [e * 0.4 + m * 0.65] * (3 * k) + [m] * k
    return (np.array(A), G), np.clip(np.array(C), 0, 1)


def block(b, name, P, tones, edge, bone, **kw):
    s, C = iced(P, tones, edge, **kw); b.add(name, s, None, bone, tint=C, fuse=False, surface="shell")


def lump(c, r, n, seed, axes=None, rough=0.09):
    """Points of an uneven ball: c its middle, r its radii, axes its own frame."""
    rs = np.random.RandomState(seed); i = np.arange(n) + 0.5; z = 1 - 2 * i / n; t = math.pi * (3 - math.sqrt(5)) * i + rs.uniform(0, 6); q = np.sqrt(1 - z * z)
    P = np.stack([q * np.cos(t), q * np.sin(t), z], 1) + rs.normal(0, 0.26, (n, 3)); P /= np.linalg.norm(P, axis=1, keepdims=True); P = P * np.array(r) * (1 + rs.uniform(-rough, rough, (n, 1)))
    return np.array(c) + (P @ np.array(axes) if axes is not None else P)


def spike(b, name, p, d, L, w, tones, bone, seed=0, k=5, sink=0.35, mid=0.45):
    """A splinter of ice: five sides to a point, a little bent."""
    rs = np.random.RandomState(seed); p, d = np.array(p, float), unit(*d); x = unit(*np.cross(d, (0.3, 1, 0.2))); y = np.cross(d, x); o = rs.uniform(-0.12, 0.12, 2); P = [p + d * L + (x * o[0] + y * o[1]) * L]
    for t, g in ((-sink, 1.0), (0.05, 1.0), (mid, 0.62)):
        P += [p + d * L * t + (x * math.cos(a) + y * math.sin(a)) * w * g * rs.uniform(0.85, 1.12) + (x * o[0] + y * o[1]) * L * max(t, 0) * 0.6 for a in 2 * math.pi * np.arange(k) / k + seed]
    V, F = hull(np.array(P), merge=5.0); b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, surface="shell")


def icicle(b, name, p, L, w, bone):
    p = np.array(p, float); V, F = lick([p + (0, 0, 0.03), p - (0, 0, L * 0.25), p - (0, 0, L * 0.65), p - (0, 0, L)], [w * 1.15, w, w * 0.55, 0.0015], (0, 1, 0), 0.95)
    b.add(name, (V, F), None, bone, tint=ramp(np.clip((p[2] - V[:, 2]) / L, 0, 1), [(0, ICE[0]), (0.5, "#7FC2D8"), (1, "#B4E0EC")]), fuse=False, surface="shell")


# --- the creature ------------------------------------------------------------------------------------------------------
LEGS = [("leg", (0.285, -0.17), (0.15, -0.09), 1.0), ("hind", (0.35, 0.02), (0.17, 0.02), 0.94), ("hind", (0.29, 0.2), (0.14, 0.12), 0.97)]


def add_body(b):
    b.add("torso", ell(S(752, 398), np.array((104, 74, 92)) * Q), HIDE, "body")
    b.add("hips", ell(S(768, 462), np.array((112, 88, 46)) * Q), FUR, "body")
    b.add("chest", ell(S(706, 338), np.array((104, 68, 78)) * Q), FUR, "body")
    b.add("mane", ell(S(664, 250), np.array((86, 76, 92)) * Q), FUR, "body")
    b.add("beard", ell(S(640, 338), np.array((58, 40, 66)) * Q), FUR, "body")
    b.add("face", ell(S(606, 262), np.array((50, 26, 40)) * Q), FUR, "body")
    for i, (tag, (x, y), (hx, hy), g) in enumerate(LEGS):
        o = np.array([x, y, 0]); h = np.array([hx, hy, 0.3]); u = unit(x - hx, y - hy, 0)
        b.add(f"thigh{i}", tube([h, (h + o) / 2 + (0, 0, 0.345 - 0.15 + 0.01), o + (0, 0, 0.315)], [0.074, 0.068, 0.058]), FUR, tag + "{s}", mirror=True)
        b.add(f"shank{i}", tube([o + (0, 0, 0.3), o + u * 0.012 + (0, 0, 0.225), o + u * 0.008 + (0, 0, 0.155)], [0.05, 0.054, 0.044]), FUR, tag + "{s}", mirror=True)
    # the hollow of the face, the shade under the mane and the belly
    b.paint(lambda P: 0.75 * smoothstep(0.36, 0.3, P[:, 2]) * (P[:, 2] > 0.25), FURSH, on=["hips"])
    b.paint(lambda P: 0.7 * inside(P[:, 2] - 0.185, 0.03), FURSH, on=["shank"])


def add_legs(b):
    for i, (tag, (x, y), (hx, hy), g) in enumerate(LEGS):
        for s, sd in ((1, "R"), (-1, "L")):
            u = unit((x - hx) * s, y - hy, 0); t = np.array([-u[1], u[0], 0]); o = np.array([x * s, y, 0]); bone = tag + sd
            # the plate at the knee, a shield that points down
            P = [o + u * a + t * c + (0, 0, z) for a, c, z in ((0.05, 0, 0.405), (0.03, 0.055, 0.362), (0.03, -0.055, 0.362), (0.052, 0.052, 0.3), (0.052, -0.052, 0.3), (0.066, 0, 0.222), (0.086, 0, 0.33), (0.0, 0.05, 0.33), (0.0, -0.05, 0.33), (0.03, 0, 0.24))]
            block(b, f"knee{i}{sd}", P, PALE, EDGE2, bone, wide=0.009, merge=8.0)
            spike(b, f"kneetip{i}{sd}", o + u * 0.03 + t * 0.026 + (0, 0, 0.375), unit(*(u * 0.25 + t * 0.2 + (0, 0, 1))), 0.062, 0.02, PALE, bone, seed=i)
            # the claw below, and the points of fur over its root
            V, F = lick([o + u * 0.008 + (0, 0, 0.175), o + u * 0.018 + (0, 0, 0.105), o + u * 0.014 + (0, 0, 0.05), o - u * 0.004 + (0, 0, 0.0)], [0.032, 0.0375, 0.026, 0.002], t, 0.82)
            b.add(f"claw{i}{sd}", (V, F), None, bone, tint=tone(V, F, PALE), fuse=False, surface="shell")
            for j in range(6):
                a = 2 * math.pi * (j + 0.3) / 6; e = u * math.cos(a) + t * math.sin(a); p = o + u * 0.01 + e * 0.036 + (0, 0, 0.172)
                b.add(f"hem{i}{j}{sd}", lick([p + (0, 0, 0.03), p + e * 0.006 - (0, 0, 0.014), p + e * 0.004 - (0, 0, 0.052)], [0.022, 0.025, 0.0015], e, 0.5), FUR if j % 2 else FURSH, bone, fuse=False)


def shell(u, v, l=0.0):
    """The shell's back: u across (-1 to 1), v down it from the nape (0) to over the tail (1)."""
    X, Y = np.interp(v, [0, 0.25, 0.5, 0.75, 1], [716, 770, 822, 862, 886]), np.interp(v, [0, 0.25, 0.5, 0.75, 1], [196, 222, 282, 366, 458])
    w = np.interp(v, [0, 0.1, 0.3, 0.55, 0.8, 0.94, 1], [66, 90, 116, 122, 108, 78, 48]); q = u * 1.12; n = unit(0, 0.86, 0.5)
    c = S(X, Y); return c + np.array([math.sin(q) / math.sin(1.12) * w * Q, 0, 0]) - n * (1 - math.cos(q)) * w * Q * 0.85 + unit(math.sin(q) * 0.9, n[1] * math.cos(q), n[2] * math.cos(q)) * l


def add_shell(b):
    lu = sibling("lupinacle"); rs = np.random.RandomState(2740); nv, nu = 13, 13; G = []
    for i, v in enumerate(np.linspace(0, 1, nv)):
        us = np.linspace(-1, 1, nu); edge = 0.03 * (i % 2) * (0 < i < nv - 1)
        top = [shell(u * (1 + edge), min(max(v + rs.uniform(-0.02, 0.02) * (0 < i < nv - 1), 0), 1), (0.03 + rs.uniform(-0.012, 0.014)) * (1 if 0 < j < nu - 1 else 0.35)) for j, u in enumerate(us)]; low = [shell(u * 0.9, v * 0.94 + 0.03, -0.035) for u in us[::-1]]; G.append(top + low)
    sh, T = lu.mantle_solid(np.array(G), [SHELL] * (nu - 1) + [ICE] * (nu + 1), closed=False)
    b.add("shell", sh, None, "body", tint=T, fuse=False, surface="shell")
    # its spikes: the greatest along the ridge, smaller toward the rim, all leaning up and back
    for i, (u, v, L, w) in enumerate(((0.0, 0.05, 0.17, 0.052), (0.42, 0.1, 0.13, 0.045), (-0.42, 0.1, 0.13, 0.045), (0.12, 0.3, 0.19, 0.06), (-0.3, 0.33, 0.15, 0.05), (0.62, 0.3, 0.15, 0.05), (-0.78, 0.34, 0.12, 0.042), (0.0, 0.52, 0.17, 0.056), (0.46, 0.56, 0.14, 0.05), (-0.45, 0.58, 0.14, 0.05), (0.92, 0.52, 0.12, 0.042), (-0.95, 0.6, 0.11, 0.04), (0.1, 0.77, 0.13, 0.05), (0.72, 0.8, 0.11, 0.042), (-0.6, 0.82, 0.11, 0.042), (0.0, 0.96, 0.085, 0.036))):
        n = shell(u, v, 1.0) - shell(u, v, 0.0); d = unit(*(n + np.array([0, 0.15, 0.62 - 0.25 * v]))); spike(b, f"spike{i}", shell(u, v, 0.03), d, L, w, PALE if i % 3 else SHELL, "body", seed=i)


LOCK, LOCK2 = [(0, FURSH), (0.25, FUR), (0.8, FURLT), (1, FURLT)], [(0, FURDK), (0.3, "#B4BFD2"), (0.8, FUR), (1, FURLT)]
tress = sibling("majesthound").tress


class Mane:
    """Long combed locks that lie on a skin and part from it at their ends."""

    def __init__(self, b, tree):
        self.b, self.tree, self.n = b, tree, 0

    def tuft(self, name, root, way, length, width, stops, bone, flick=0.04, thick=0.24):
        p, d, P, N = np.array(root, float), np.array(way, float), [], None
        for i in range(6):
            t = i / 5; q = self.tree.find_nearest(Vector(p)); m = np.array(q[1]) if N is None else unit(*(np.array(q[1]) * 0.45 + N * 0.55)); N = m; d = unit(*(d - m * (d @ m)))
            P.append(np.array(q[0]) + m * (width * 0.1 * min(t * 4, 1) - 0.02 * (1 - t) ** 3 + flick * 1.25 * max(t - 0.35, 0) ** 1.6 / 0.42)); p = np.array(q[0]) + d * length / 5
        q = self.tree.find_nearest(Vector(P[2])); w = width / 2
        tress(self.b, f"{name}{self.n}", P, [w * 0.6, w * 0.95, w * 0.92, w * 0.7, w * 0.36, 0], [w * 0.3, w * 0.34, w * 0.32, w * 0.27, w * 0.18, 0], bone, stops=stops, ridges=3, face=np.array(q[1]), n=11, m=14, seed=1.7 * self.n, deep=0.16); self.n += 1


def add_mane(b, tree):
    f = Mane(b, tree); rs = np.random.RandomState(40)
    A, B_ = LOCK, LOCK2
    # wide locks combed back over the crown and the sides, the hindmost first; then down the breast to a point
    for r, (rows, L) in enumerate((([(700, 180, 40), (706, 236, 78), (700, 290, 88)], 0.25), ([(668, 164, 32), (672, 214, 76), (668, 268, 86), (664, 316, 80)], 0.26), ([(634, 172, 16), (636, 194, 54), (636, 238, 76), (634, 288, 76)], 0.25), ([(604, 206, 14), (606, 204, 40), (612, 232, 66), (606, 276, 62), (604, 312, 56)], 0.22))):
        for i, (X, Y, x) in enumerate(rows):
            for s in (1, -1):
                f.tuft("mane", S(X, Y, x * s), (0.35 * s, 1.0, (0.9, 0.45, 0.0, -0.5, -0.9)[i]), L * rs.uniform(0.9, 1.15), 0.11, A if (i + r) % 3 else B_, "body", flick=0.045, thick=0.24)
    for r, (Y, wide, count, L, w) in enumerate(((398, 24, 3, 0.15, 0.1), (384, 36, 3, 0.15, 0.1), (358, 48, 4, 0.17, 0.105), (326, 60, 5, 0.18, 0.105), (300, 62, 4, 0.16, 0.1))):
        for i in range(count):
            q = i / (count - 1) * 2 - 1; f.tuft("bib", S(610 + 34 * q * q, Y, wide * q), (0.12 * q, 0.02, -1), L * rs.uniform(0.9, 1.12), w, A if (i + r) % 3 else B_, "body", flick=0.022, thick=0.24)
    for i, (X, Y, x, d, L) in enumerate(((596, 288, 56, (0.5, 0.75, -0.55), 0.17), (592, 306, 42, (0.35, 0.4, -0.9), 0.17), (598, 262, 72, (0.55, 1.0, -0.15), 0.17))):       # the cheeks
        for s in (1, -1):
            f.tuft("cheek", S(X, Y, x * s), np.array(d) * (s, 1, 1), L, 0.095, A, "body", flick=0.035, thick=0.24)
    for i, (x, d, L) in enumerate(((0, (0, 0.55, 1), 0.13), (22, (0.45, 0.7, 1), 0.12), (-22, (-0.45, 0.7, 1), 0.12), (10, (0.2, 1, 0.8), 0.13), (-12, (-0.2, 1, 0.8), 0.13))):       # the crest
        p = S(650 + 6 * i, 172, x); e = unit(*d); V, F = lick([p - e * 0.03, p + e * L * 0.35, p + e * L * 0.75 + (0, 0.01, 0), p + e * L + (0, 0.035, 0)], [0.032, 0.038, 0.024, 0.0015], (0, -1, 0.5), 0.4); b.add(f"crest{i}", (V, F), None, "body", tint=ramp(np.clip((V - p) @ e / L, 0, 1), A), fuse=False)


def add_face(b, tree):
    for s in (1, -1):
        # white brows that come down hard on the beak and fly out into points
        P = [S(576, 252, 7 * s), S(574, 235, 27 * s), S(580, 218, 51 * s), S(598, 200, 78 * s)]; V, F = lick(P, [0.015, 0.023, 0.024, 0.0015], (0, -1, 0.3), 0.75); b.add(f"brow{s}", (V, F), FURLT, "body", fuse=False)
        P = [S(578, 234, 20 * s), S(586, 213, 40 * s), S(602, 188, 58 * s)]; b.add(f"browb{s}", lick(P, [0.018, 0.022, 0.0015], (0, -1, 0.3), 0.6), FUR, "body", fuse=False)
        # a feeler of ice from over each brow, broad and broken at its end
        o, e = S(592, 226, 26 * s), S(600, 142, 66 * s); d = e - o; x = unit(d[2] * s, 0, -d[0] * s); y = np.array([0, 1.0, 0])
        P = [o + d * t + x * a * s + y * c for t, a, c in ((0, -0.011, 0), (0, 0.011, 0), (0, 0, 0.012), (0, 0, -0.012), (0.4, -0.012, 0), (0.4, 0.016, 0), (0.4, 0, -0.012), (0.62, 0.03, 0), (0.62, -0.011, 0), (0.62, 0, -0.013), (0.62, 0, 0.013), (1.0, 0.004, 0))]
        V, F = hull(np.array(P), merge=4.0); b.add(f"feeler{s}", (V, F), None, "body", tint=tone(V, F, PALE), fuse=False, surface="shell")
        # the hooked jaws either side of the beak
        P = [S(576, 288, 18 * s), S(566, 298, 35 * s), S(558, 318, 37 * s), S(554, 333, 21 * s)]; V, F = lick(P, [0.02, 0.026, 0.021, 0.002], (0, -1, 0), 0.9); b.add(f"hook{s}", (V, F), None, "body", tint=tone(V, F, HOOK), fuse=False, surface="shell")
    # the beak: a short hooked bill, a small tooth under it
    P = [S(X, Y, x) for X, Y, x in ((590, 262, 16), (590, 262, -16), (568, 268, 10), (568, 268, -10), (560, 280, 9), (560, 280, -9), (582, 296, 15), (582, 296, -15), (556, 296, 0), (562, 306, 0), (584, 252, 0))]; V, F = hull(np.array(P), merge=6.0)
    b.add("beak", (V, F), None, "body", tint=tone(V, F, BEAK), fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"fang{s}", hull(np.array([S(X, Y, x * s) for X, Y, x in ((572, 294, 6), (572, 294, 17), (580, 294, 11), (566, 294, 11), (568, 314, 12))])), "#C9D2D4", "body", fuse=False, surface="shell")


FISTS = [("R", 1, (0.30, -0.375, 0.425), 0.158, (0.352, 0.03, 0.525), 3), ("L", -1, (0.315, -0.365, 0.505), 0.152, (0.35, 0.03, 0.54), 11)]


SHAG = []


def add_shag(b):
    """Its arms' long fur: wide locks that hang down the shoulder and stream back off the forearm over the elbow."""
    f = Mane(b, b.skin(0.0125)); rs = np.random.RandomState(12)
    for s, bone, h, e, d in SHAG:
        x = np.array([s, 0, 0]); z = np.array([0, 0, 1.0])
        for i, (p, w, l) in enumerate(((h + x * 0.1 + z * 0.04, (0.5 * s, 0.15, -1), 0.17), (h + x * 0.05 + z * 0.09 - (0, 0.06, 0), (0.7 * s, -0.2, -0.8), 0.17), (h + x * 0.06 + z * 0.08 + (0, 0.07, 0), (0.6 * s, 0.6, -0.8), 0.17), (h + x * 0.06 - (0, 0.1, 0.02), (0.6 * s, 0.1, -1), 0.15),
                                       (e - d * 0.02 + z * 0.09, (0.15 * s, 1, 0.1), 0.17), (e + d * 0.06 + z * 0.085 + x * 0.05, (0.3 * s, 1, 0.0), 0.17), (e + d * 0.05 + x * 0.1 + z * 0.02, (0.3 * s, 1, -0.1), 0.17), (e + d * 0.05 + x * 0.08 - z * 0.05, (0.25 * s, 1, -0.4), 0.17), (e + d * 0.05 - z * 0.09, (0.1 * s, 1, -0.4), 0.15), (e + d * 0.14 + z * 0.09, (0.1 * s, 1, 0.1), 0.15), (e + d * 0.14 + x * 0.09, (0.2 * s, 1, -0.1), 0.15), (e + x * 0.08 - z * 0.02, (0.3 * s, 0.9, -0.6), 0.14))):
            f.tuft("shag", p, w, l * 1.25 * rs.uniform(0.9, 1.15), 0.115, LOCK if i % 3 else LOCK2, bone, flick=0.05, thick=0.24)


def add_arms(b):
    for sd, s, c, r, e, seed in FISTS:
        bone = "arm" + sd; c, e = np.array(c) * (s, 1, 1), np.array(e) * (s, 1, 1); h = S(716, 296, 104 * s); d = unit(*(c - e)); x = unit(*np.cross(d, (0, 0, 1.0))); y = np.cross(x, d); M = np.stack([x, d, y]); L = np.linalg.norm(c - e)
        b.add("delt" + sd, ell(h, (0.116, 0.112, 0.112)), FUR, bone); b.add("upper" + sd, tube([h, (h + e) / 2 + (0.02 * s, 0.015, 0), e], [0.1, 0.092, 0.092]), FUR, bone)
        b.add("fore" + sd, tube([e, e + d * L * 0.3, e + d * L * 0.55], [0.094, 0.1, 0.086]), FUR, bone)

        SHAG.append((s, bone, h, e, d))
        # the cuff: slabs of ice that flare back over the fur, broken at their edge
        w = e + d * L * 0.5
        for i in range(7):
            a = 2 * math.pi * (i + 0.2) / 7; n = x * math.cos(a) + y * math.sin(a); t = np.cross(d, n); g = 0.062
            P = [w + n * q + t * z * g + d * k for q, z, k in ((0.082, -1, 0.1), (0.082, 1, 0.1), (0.128, -0.95, 0.09), (0.128, 0.95, 0.09), (0.138, -1.02, 0.02), (0.138, 1.02, 0.02), (0.1, -0.9, -0.01), (0.1, 0.9, -0.01), (0.156, -0.35 + 0.7 * (i % 2), -0.062 - 0.02 * (i % 3)), (0.115, -0.35 + 0.7 * (i % 2), -0.04))]
            block(b, f"cuff{sd}{i}", P, ICE, EDGE, bone, wide=0.006, merge=9.0)
        # the fist: one great block of ice, the thumb a smaller one on its inner side
        block(b, "fist" + sd, lump(c, (r, r * 0.92, r * 1.04), 30, seed, M), ICE, EDGE, bone, merge=17.0, wide=0.007)
        block(b, "thumb" + sd, lump(c + (-0.075 * s, -0.035, 0.112), (0.078, 0.105, 0.07), 20, seed + 4), ICE, EDGE, bone, merge=17.0, wide=0.006)
        for i, (u, v, l, k) in enumerate(((-0.075, -0.03, 0.1, 0.017), (0.01, -0.06, 0.165, 0.025), (0.082, -0.01, 0.12, 0.019), (-0.03, 0.075, 0.13, 0.02), (0.06, 0.11, 0.1, 0.017))):
            icicle(b, f"icicle{sd}{i}", c + np.array([u * s, v, -r * math.sqrt(max(1 - (u * u + v * v) / (r * r) * 0.9, 0.12)) + 0.012]), l, k, bone)


EYE = [(-1.08, -0.72), (-0.5, -0.1), (0.05, 0.3), (0.55, 0.62), (1.05, 0.82), (0.98, 0.1), (0.55, -0.6), (0.0, -0.86), (-0.6, -0.92)]


def glacipincer(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.6)
    add_body(b); tree = b.skin(0.0115)
    add_mane(b, tree); add_face(b, tree); add_legs(b); add_shell(b)
    for s in (1, -1):                                                                  # the dark hollow each eye burns in, open or shut
        b.add(f"socket{s}", cutout(so.Face(tree, S(584, 258, 30), (0.5, -0.86, 0.05), s).at, [(u * 0.042 * 1.5, v * 0.034 * 1.42) for u, v in EYE], 0.0045, 0.012, 0.014), INK, "body", fuse=False, surface="skin")
    b.build(voxel=0.0115, smooth=4, band=0.006, wband=0.04)
    lit = lambda u, v: ramp(np.clip(np.hypot(u + 0.1, v + 0.15), 0, 1), [(0, "#E4FFFF"), (0.4, LIT), (1, "#2FB4CC")])
    eyes_of(b, tree, S(584, 258, 30), (0.5, -0.86, 0.05), (0.042, 0.034), EYE, [(None, lit, (0.3, 0.9, 0.95))], INK, brow=(0.02, 0.6), line=0.36, head="body", rim=1.02, shut="#46B4C8", base=0.0045)
    add_arms(b); add_shag(b)
    b.build(voxel=0.0125, smooth=4, band=0.006, wband=0.04, name="arms")
    k.export(out)


if __name__ == "__main__":
    glacipincer(*args())
