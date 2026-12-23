# Lupinacle (No. 2745 of our own, grown from Lycanroc) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lupinacle.py -- <the export's Lupinacle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2745-Lupinacle.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Lycanroc grown into the wolf a pack follows. The rocks of its mane have become a
# mantle of stone round its neck, high behind the head and falling to a point on the breast, with the beds of three hours
# running through it, sand, red and gold; more slabs lie on its withers over a saddle of dark fur, chips of rock in its
# coat, a long tail that ends in a spike of the same banded stone; a tall grey wolf's head with eyes like embers.
# Everything is measured in the model's own height. `mantle_solid` (flat-faced stone over a net of stations, a colour a
# face) is what the bands of the mantle and the spike are cut in.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, tri, frames, sibling, args

te = sibling("terrakhan")
cb, Bird, ramp, cutout, lick, tone, Fur, so = te.cb, te.Bird, te.ramp, te.cutout, te.lick, te.tone, te.Fur, te.so
Sheet, Limb, boulder, stony, flap = te.Sheet, te.Limb, te.boulder, te.stony, te.flap
ins = sibling("inspectoose")
on_skin, eyes_of, tips = ins.on_skin, ins.eyes_of, ins.tips

COAT, LIGHT, SHADE, HEAD, BELLY = "#8B7B66", "#A8987D", "#6E604E", "#6E614E", "#695A4B"
DARK, DARK2 = "#3C3D39", "#2C2D2B"
STONE, RED, GOLD = ("#AE9973", "#C9B78F", "#786645"), ("#6E2428", "#8E3A38", "#4A171B"), ("#B27E36", "#D09E52", "#7D5422")
NOSE, CLAW, INK, EARIN = "#262321", ("#5F5245", "#85776A", "#40372E"), "#1D1916", "#4B4036"
Q = 1 / 520
S = Sheet(680, 655, Q)
HC, BIG = np.array([838.0, 246.0]), 1.17                      # the head made larger about its nape
hd = lambda X, Y, x=0.0: S(HC[0] + (X - HC[0]) * BIG, HC[1] + (Y - HC[1]) * BIG, x * BIG)

TRUNK = Limb(S, [(545, 376, 32, 0, 36), (574, 390, 72, 0, 64), (622, 394, 82, 0, 68), (672, 398, 86, 0, 71), (722, 402, 94, 0, 79), (768, 406, 104, 0, 82), (808, 404, 84, 0, 66), (836, 396, 38, 0, 38)], ref=(0, 0, 1))
FORE = Limb(S, [(782, 420, 66, 40, 44), (780, 484, 47, 50, 38), (764, 530, 34, 58, 30), (770, 575, 27, 57, 25), (780, 608, 26, 55, 25), (789, 625, 26, 55, 27)])
HIND = Limb(S, [(582, 400, 72, 38, 46), (586, 458, 60, 49, 44), (566, 508, 42, 55, 35), (535, 545, 29, 57, 28), (527, 580, 24, 55, 25), (536, 622, 26, 55, 27)])


def add_body(b):
    b.add("trunk", TRUNK.shape(28), COAT, "body"); b.add("fore", FORE.shape(20), COAT, "leg{s}", mirror=True); b.add("hind", HIND.shape(20), COAT, "hind{s}", mirror=True)
    cb.paws(b, "paw", "leg{s}", LIGHT, CLAW, S(800, 655, 56), (0.062, 0.08, 0.04), size=0.72); cb.paws(b, "hpaw", "hind{s}", LIGHT, CLAW, S(548, 655, 56), (0.058, 0.074, 0.037), size=0.72)
    b.add("neck", tube([S(785, 345), S(815, 290), S(846, 250)], np.array([68, 66, 52]) * Q), COAT, "head"); b.add("nape", ell(S(806, 236), np.array((48, 40, 54)) * Q), COAT, "head")
    # the head: a broad skull, cheeks, a long square muzzle
    b.add("skull", ell(hd(876, 230), np.array((45, 46, 39)) * Q * BIG), HEAD, "head")
    b.add("cheek", ell(hd(874, 256, 22), np.array((31, 40, 31)) * Q * BIG), HEAD, "head", mirror=True)
    b.add("muzzle", tube([hd(903, 252), hd(930, 263), hd(953, 270)], np.array([27, 20.5, 16]) * Q * BIG), HEAD, "head")
    b.add("lip", tube([hd(905, 266, 9), hd(932, 276, 7.5), hd(949, 280, 5)], np.array([17, 13, 9.5]) * Q * BIG), HEAD, "head", mirror=True)
    b.add("jaw", tube([hd(890, 282), hd(918, 291), hd(938, 292)], np.array([19, 12.5, 9]) * Q * BIG), HEAD, "head")
    b.add("browf", tube([hd(916, 243, 8), hd(908, 233, 20), hd(894, 230, 32)], np.array([7, 9.5, 7]) * Q * BIG), HEAD, "head", mirror=True)
    z = lambda Y: (655 - Y) * Q; y = lambda X: (680 - X) * Q
    # pale down the legs and under the jaw, brown under the belly, the dark saddle
    for on, Y0 in ((["fore", "paw"], 545), (["hind", "hpaw"], 525)):
        b.paint(lambda P, Y0=Y0: smoothstep(z(Y0 - 45), z(Y0 + 25), P[:, 2]), LIGHT, on=on)
    b.paint(lambda P: 0.9 * smoothstep(z(425), z(452), P[:, 2]) * inside(np.abs(P[:, 0]) - 0.1, 0.02), BELLY, on=["trunk"])
    def saddle(P):
        X = 680 - P[:, 1] / Q; Y = 655 - P[:, 2] / Q; low = np.interp(X, [535, 560, 600, 660, 720, 770, 800, 850], [322, 342, 364, 384, 418, 452, 486, 520])
        return inside(Y - low - 15 * tri((X + 20 * np.abs(P[:, 0]) / 0.1) / 27) - 5 * tri(X / 11), 2.5)
    b.paint(saddle, DARK, on=["trunk", "fore"])
    def pale(P):                                                                      # the wolf's mask
        c = hd(876, 230); d = P - c; yy = -d[:, 1] / (Q * BIG); zz = d[:, 2] / (Q * BIG); line = np.interp(yy, [-40, -10, 8, 24, 45, 70, 90], [-50, -20, -4, -12, -10, -14, -18])
        return inside(zz - line - 2.5 * tri(yy / 11) * (yy < 25), 2.0) * (P[:, 2] > z(330))
    b.paint(pale, LIGHT, on=["skull", "cheek", "muzzle", "lip", "jaw"]); b.paint(lambda P: 0.7 * smoothstep(z(330), z(290), P[:, 2]) * 1.0, LIGHT, on=["neck"])


# --- the stone -------------------------------------------------------------------------------------------------------
def mantle_solid(G, colours, closed=True):
    """Stone over a net of stations (n x m x 3, each ring closed): every face flat and of its own tone; colours[j] is the
    metal (three tones) of the faces between places j and j + 1 of a ring."""
    n, m = G.shape[:2]; V, F, C = [], [], []
    mid = G.mean(axis=1)
    for i in range(n if closed else n - 1):
        k = (i + 1) % n; c = (mid[i] + mid[k]) / 2
        for j in range(m):
            l = (j + 1) % m
            for q in ((G[i, j], G[i, l], G[k, l]), (G[i, j], G[k, l], G[k, j])):
                q = np.array(q); nr = np.cross(q[1] - q[0], q[2] - q[0])
                if np.linalg.norm(nr) < 1e-9:
                    continue
                F.append([len(V), len(V) + 1, len(V) + 2]); V.extend(q); C.extend([j] * 3)
    if not closed:
        for r, sgn in ((G[0], -1), (G[-1], 1)):
            F.append(list(range(len(V), len(V) + m))[::sgn]); V.extend(r); C.extend([0 if sgn < 0 else m - 1] * m)
    V, F = outward((np.array(V), F)); T = np.zeros_like(V); C = np.array(C)
    for j in set(C.tolist()):
        T[C == j] = tone(V, F, colours[j])[C == j]
    return (V, F), T


# the mantle, degrees round from the breast: its edge by the head and its edge on the shoulders (X, Y, x)
RIMS = [(0, (900, 356, 0), (868, 446, 0)), (30, (888, 338, 34), (838, 414, 52)), (60, (856, 312, 60), (796, 374, 86)), (90, (822, 266, 72), (752, 330, 100)), (120, (804, 212, 66), (712, 288, 98)), (150, (800, 174, 40), (690, 250, 70)), (180, (793, 160, 0), (682, 228, 0))]
BEDS = [(0.0, STONE), (0.1, STONE), (0.40, RED), (0.515, GOLD), (0.585, RED), (0.72, GOLD), (0.78, STONE), (0.93, STONE)]


def add_mantle(b):
    rs = np.random.RandomState(2745); A = np.array([r[0] for r in RIMS], float); f = lambda a, k: np.array([np.interp(abs(a), A, [r[k][i] for r in RIMS]) for i in range(3)]) * (1, 1, np.sign(a) if a else 0)
    # blocks of rock standing side by side, each a little more or less proud than its neighbour, the beds running on through them
    blocks = [(-180, -140, 9), (-140, -92, -1), (-92, -34, 7), (-34, 24, 0), (24, 58, 8), (58, 104, -1), (104, 142, 9), (142, 180, 1)]; G = []
    B = [q[0] for q in BEDS] + [1.0]
    for p0, p1, h in blocks:
        ks = np.linspace(p0, p1, 5 if p1 - p0 > 50 else 4)
        if p0 < 0 < p1:
            ks = np.array([p0, -14, 0, 13, p1])
        e0, e1 = rs.uniform(-0.1, 0.04) if h > 3 else rs.uniform(0.02, 0.07), rs.uniform(0.0, 0.1) if h > 3 else rs.uniform(-0.06, 0.0)
        for i, a in enumerate(ks):
            a = a + (0.6 if i == 0 else -0.6 if i == len(ks) - 1 else 0); I, O = f(a, 1), f(a, 2); d = O - I; I, O = I + d * (e0 + rs.uniform(-0.025, 0.025)), O + d * (e1 + rs.uniform(-0.035, 0.035)); t = abs(a) / 180
            c = np.array([np.interp(t, [0, 0.5, 1], [820, 770, 735]), np.interp(t, [0, 0.5, 1], [350, 320, 290]), 0]); w = (I + O) / 2 - c; w = w / np.linalg.norm(w); ring = []; jag = rs.uniform(-0.014, 0.014)
            for v in B:
                bulge = (17 + h) * (0.62 + 0.75 * math.sin(math.pi * min(max(v, 0.06), 0.9)) ** 0.8) * (0.55 if v == 0 else 0.72 if v == 1 else 1) + rs.uniform(-3, 3) * (0.1 < v < 0.4 or v > 0.78)
                q = I + (O - I) * (v + jag * (0.3 < v < 0.9)) + w * bulge; ring.append(S(*q))
            ring += [S(*(O - w * 14)), S(*((I + O) / 2 - w * 30)), S(*(I - w * 26))]; G.append(ring)
    shape, T = mantle_solid(np.array(G), [q[1] for q in BEDS] + [STONE] * 4)
    b.add("mantle", shape, None, "body", tint=T, fuse=False, surface="shell")
    # slabs bedded one on another over the withers
    for i, (X, Y, l, h, w, droop, tilt) in enumerate(((702, 270, 40, 17, 78, 46, 10), (672, 292, 48, 17, 74, 44, 8), (640, 312, 44, 13, 60, 34, 8))):
        P = []
        for u in (-1, -0.62, 0, 0.62, 1):
            for e, g, k in ((-1, 0.45, 1), (-0.72, 1, 1), (0.7, 1, 0.9), (1, 0.4, 0.85), (-0.94, -0.8, 1), (0.9, -0.8, 0.9)):
                P.append(S(X + e * l * (1 - 0.32 * u * u) + rs.uniform(-4, 4), Y - g * h * (1 - 0.35 * abs(u) ** 3) + droop * abs(u) ** 2.2 + tilt * e * 0.4 * -1, u * w * k + rs.uniform(-3, 3)))
        stony(b, f"slab{i}", hull(P, merge=8.0), STONE, "body")
    # plates down over each shoulder and chips in the coat
    for s in (1, -1):
        for i, (X, Y, x, w, h, t) in enumerate(((760, 366, 78, 0.052, 0.07, 0.022), (724, 344, 74, 0.05, 0.058, 0.022), (806, 398, 60, 0.04, 0.05, 0.02))):
            boulder(b, f"plate{i}{s}", S(X, Y, x * s), (0.85 * s, -0.1, 0.5), (0, -0.7, -0.7), w, h, t, STONE, "body", seed=5 * i + (s > 0))


def add_chips(b, tree):
    for i, (X, Y, x, w, h, bn) in enumerate(((604, 322, 40, 0.026, 0.015, "body"), (640, 344, 60, 0.03, 0.016, "body"), (690, 360, 70, 0.034, 0.018, "body"), (742, 414, 74, 0.017, 0.032, "body"), (760, 444, 78, 0.016, 0.03, "leg{s}"), (786, 424, 78, 0.015, 0.026, "body"), (596, 400, 78, 0.012, 0.024, "hind{s}"), (570, 436, 86, 0.012, 0.022, "hind{s}"), (796, 492, 84, 0.012, 0.02, "leg{s}"))):
        for s in (1, -1):
            q = tree.find_nearest(Vector(S(X, Y, x * s))); boulder(b, f"chip{i}{s}", np.array(q[0]), np.array(q[1]), (0, 0.4, 1), w, h, 0.012, STONE, bn.format(s="R" if s > 0 else "L"), seed=40 + i, k=5)


# --- the fur ---------------------------------------------------------------------------------------------------------
DK = [(0, DARK2), (0.5, DARK), (1, "#4A4B46")]
CT = [(0, SHADE), (0.4, COAT), (1, "#A8977E")]
PL = [(0, "#A39378"), (0.5, LIGHT), (1, "#C2B296")]


def add_fur(b, tree):
    f = Fur(b, tree); rs = np.random.RandomState(45); kw = dict(thick=0.26, flick=0.012)
    # the dark breast under the mantle's point, and the saddle's hem
    for r, (Y, X, wide, count, L) in enumerate(((452, 838, 34, 5, 0.1), (430, 842, 46, 6, 0.1), (408, 846, 54, 6, 0.09))):
        for i in range(count):
            q = (i + 0.4 * (r % 2)) / (count - 1 + 0.4 * (r % 2)) * 2 - 1; f.tuft("breast", S(X - 20 * q * q, Y, wide * q), (-0.2 * q, 0.15, -1), L * rs.uniform(0.85, 1.2), 0.055, DK, "body", **kw)

    # the ruff of its cheeks, combed back, and a rough crest between the ears
    for i, (X, Y, x, d, L, c) in enumerate(((862, 228, 42, (0.95, 0.8, 0.12), 0.07, CT), (864, 246, 47, (0.95, 0.75, -0.25), 0.08, CT), (870, 264, 47, (0.8, 0.6, -0.65), 0.08, PL), (880, 282, 38, (0.5, 0.4, -0.95), 0.075, PL), (868, 212, 38, (0.85, 0.9, 0.45), 0.055, CT))):
        for s in (1, -1):
            p, e = hd(X, Y, (x - 6) * s), unit(*(np.array(d) * (s, 1, 1))); V, F = lick([p - e * 0.03, p + e * L * 0.35, p + e * L * 0.8, p + e * L * 1.35 + (0, 0, -0.008)], [0.026, 0.033, 0.023, 0.0015], (0.75 * s, -0.6, 0.2), 0.42)
            b.add(f"cheekruff{i}{s}", (V, F), None, "head", tint=ramp(np.clip((V - p) @ e / (L * 1.35), 0, 1), [(0, HEAD)] + c[1:] if c is CT else c), fuse=False)
    for i, (x, L) in enumerate(((0, 0.075), (13, 0.065), (-13, 0.065))):
        f.tuft("crest", hd(882, 196, x), (x * 0.012, 1, 0.3), L, 0.034, CT, "head", thick=0.4, flick=0.026)
    for i in range(5):                                                                 # the throat
        q = i / 2 - 1; f.tuft("throat", hd(884, 302, 20 * q), (0.15 * q, 0.15, -1), 0.08, 0.045, PL, "head", thick=0.3, flick=0.01)


TAILP = [(538, 372, 0), (510, 420, 16), (490, 478, 40), (468, 518, 68), (446, 524, 88), (430, 498, 100)]


def add_tail(b):
    P = [S(*p) for p in TAILP]; R = np.array([22, 29, 34, 33, 27, 17]) * Q
    b.add("tail", outward(tube(P, R, seg=18, per=6)), COAT, "tail", fuse=False)
    L = spline(P, n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 6), R); rs = np.random.RandomState(9)
    # long locks lying along it, their tips a little clear
    for i, j in enumerate(np.linspace(3, 49, 8).astype(int)):
        for g in range(5):
            a = 2 * math.pi * (g + 0.5 * (i % 2)) / 5; x = np.cross(T[j], (0, 0.3, 1.0)); x = unit(*x); u = np.cross(x, T[j]); n0 = x * math.cos(a) + u * math.sin(a); q = lambda k, h: L[min(j + k, 59)] + n0 * (r[min(j + k, 59)] + h)
            w = 0.043 * rs.uniform(0.85, 1.15); c = [(0, SHADE), (0.55, COAT), (1, "#BFAF94")] if n0[2] > -0.35 else [(0, SHADE), (1, COAT)]; V, F = lick([q(-3, -0.02), q(5, -0.002), q(11, 0.002), q(18, 0.03)], [w * 0.5, w, w * 0.75, 0.002], n0, 0.3); t = np.clip(((V - q(-3, 0)) @ T[min(j + 4, 59)]) / 0.2, 0, 1)
            b.add(f"brush{i}{g}", (V, F), None, "tail", tint=ramp(t, c), fuse=False)
    # the spike of banded stone it ends in
    A, Z = S(446, 516, 88), S(412, 384, 112); D = Z - A; e1 = unit(*np.cross(D, (0.5, -0.85, 0.1))); e2 = unit(*np.cross(D, e1)); G = []
    for i, (t, w) in enumerate(((0.0, 14), (0.12, 23), (0.22, 24.5), (0.34, 24), (0.43, 22.5), (0.62, 17), (0.82, 10), (1.0, 1.2))):
        G.append([A + D * (t + 0.02 * math.sin(3 * a + 1)) + (0, 0.02 * math.sin(math.pi * t), 0) + (e1 * math.cos(a) + e2 * math.sin(a) * 0.86) * w * Q * rs.uniform(0.92, 1.08) for a in 0.4 + np.linspace(0, 2 * math.pi, 6, endpoint=False)])
    G = np.array(G); V, F, T_ = [], [], []
    for i, m in enumerate((GOLD, GOLD, RED, GOLD, STONE, STONE, STONE)):
        (v, f), c = mantle_solid(G[i:i + 2], [m] * 6, closed=False); F += [[q + len(V) for q in x] for x in f]; V.extend(v); T_.extend(c)
    b.add("spike", (np.array(V), F), None, "tail", tint=np.array(T_), fuse=False, surface="shell")


def add_head(b, tree):
    for s in (1, -1):
        # tall ears, broad at the root, dark within
        P = [hd(868, 214, 24 * s), hd(866, 188, 31 * s), hd(863, 162, 36 * s), hd(862, 138, 38 * s)]; n = unit(0.45 * s, -0.86, 0.1); x = np.cross(n, (0, 0, 1.0))
        b.add(f"ear{s}", flap(P, [0.05, 0.048, 0.031, 0.002], 0.019, x), HEAD, "head", fuse=False)
        b.add(f"earin{s}", flap([np.array(p) + n * 0.0125 - (0, 0, 0.004) for p in (hd(867, 208, 25 * s), hd(865, 186, 31 * s), hd(863.5, 164, 35 * s), hd(863, 149, 37 * s))], [0.031, 0.031, 0.018, 0.002], 0.0115, x), EARIN, "head", fuse=False)
        for i, (dx, L) in enumerate(((-0.02, 0.052), (0.0, 0.07), (0.02, 0.048))):
            p = hd(868, 208, 25 * s) + n * 0.026 + x * dx; b.add(f"eartuft{i}{s}", lick([p - (0, 0, 0.012), p + (0, 0, L * 0.4) + n * 0.004, p + (0, 0, L)], [0.012, 0.012, 0.001], n, 0.5), LIGHT, "head", fuse=False)
        on_skin(b, f"mouth{s}", tree, [hd(962, 285, 1 * s), hd(948, 291, 9 * s), hd(930, 288, 15 * s), hd(910, 284, 22 * s), hd(900, 288, 26 * s)], [0.005, 0.0062, 0.0062, 0.006, 0.002], INK, "head")
        # pale spots over the eyes, a dark mark from their corners down the nose
        at = so.Face(tree, hd(903, 224, 25), (0.55, -0.7, 0.5), s).at; g = 1
        b.add(f"spot{s}", cutout(at, [(-0.018, -0.008), (0.0, 0.002), (0.018, 0.006), (0.024, 0.018), (0.002, 0.018), (-0.016, 0.01)], 0.0045, 0.012, 0.012), "#C2B498", "head", fuse=False)
    b.add("nose", ell(hd(966, 263), (0.027, 0.021, 0.019), deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")


EYE = [(-1.08, -0.5), (-0.55, 0.12), (0.0, 0.42), (0.55, 0.7), (1.08, 0.78), (0.92, 0.0), (0.45, -0.68), (-0.15, -0.88), (-0.7, -0.78)]
ember = lambda u, v: ramp(np.clip(np.hypot(u + 0.02, v), 0, 1), [(0, "#FFC84A"), (0.55, "#F79A2C"), (1, "#D8601C")])


def lupinacle(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.522)
    add_body(b); tree = b.skin(0.0098)
    add_fur(b, tree); add_mantle(b); add_chips(b, tree); add_tail(b); add_head(b, tree)
    b.build(voxel=0.0098, smooth=4, band=0.005, wband=0.04)
    eyes_of(b, tree, hd(907, 243, 21), (0.6, -0.78, 0.12), (0.0345, 0.023), EYE, [(None, ember, (1.0, 0.6, 0.15)), (so.oval(0.24, 0.55, (0.0, -0.06), n=14), "#3A1408", None), (so.oval(0.13, 0.17, (0.14, 0.16), n=10), "#FFFFFF", None)],
            INK, brow=(0.05, 0.62), line=0.36, rim=1.26)
    k.export(out)


if __name__ == "__main__":
    lupinacle(*args())
