# Drampa sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/drampa.py -- <the export's Drampa.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a dragon old
# enough to be everybody's grandfather. The neck rises out of the back in one long hoop, green outside and pale within, and
# lets the head down in front, broad and lipless, with gold curls for eyebrows over round pink eyes, a beard, and white
# hair that hangs like a wig. The body lies in its own coat, a heap of soft white leaves; a cloud of a tail stands up
# behind and curls over at the tips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel
GREEN, GREENDK, GREENLT, PALE, PALEDK, CREAM, CREAMDK, GOLD, GOLDDK, PINK, PINKDK, INK = "#3F9284", "#2C7065", "#55AA9A", "#CFDDB4", "#A9BA8E", "#F4F0E0", "#CDC6B0", "#F6D334", "#D7AA1C", "#EDA7C4", "#C97C9C", "#1C2523"
q = 0.00192
NECK = [(248, 306, 0, 31), (254, 276, 0, 30), (266, 236, 0, 25), (280, 196, 0, 20), (284, 160, 0, 20), (270, 132, 0, 20), (246, 123, 0, 19.5), (218, 132, 0, 19), (198, 158, 0, 18), (188, 194, -4, 17.5), (179, 228, -10, 18), (156, 256, -6, 24), (128, 262, 8, 34)]


def add_body(b, V):
    V.flesh("neck0", "body", NECK[:7], GREEN, seg=26); V.flesh("neck1", "head", NECK[6:], GREEN, seg=26); V.flesh("trunk", "body", [(252, 312, 0, 32), (290, 304, 0, 39), (330, 298, 0, 41), (362, 296, 0, 34), (376, 298, 0, 22)], GREEN, seg=28)
    V.flesh("hook", "body", [(346, 272, 0, 17), (353, 246, 0, 13), (348, 229, 0, 11), (334, 224, 0, 8), (319, 237, 0, 1.5)], GREEN)
    IN = [(222, 292), (238, 250), (256, 220), (270, 192), (273, 170), (262, 152), (240, 150), (218, 158), (224, 146), (246, 139), (270, 143), (286, 162), (290, 186), (283, 218), (270, 250), (262, 296)]
    b.paint(lambda P: lx.poly_mask(*V.pic(P), IN, edge=2.6), PALE, on=["neck0"]); b.paint(lambda P: 0.6 * smoothstep(-2 * q, -20 * q, (P @ V.N) - V.K(V.pic(P)[0]) * q), GREENDK, on=["neck", "trunk"])
    b.paint(lambda P: 0.5 * np.exp(-(((np.stack(V.pic(P), 1) - (222, 118)) / (40, 12)) ** 2).sum(1)) * (P @ V.N > V.K(V.pic(P)[0]) * q), GREENLT, on=["neck"])
    for i, L in enumerate(([(360, 270, 6, 10), (370, 250, 6, 11), (374, 238, 6, 8), (378, 228, 5, 1)], [(366, 280, 8, 9), (380, 264, 8, 10), (388, 252, 8, 6), (392, 246, 7, 1)], [(370, 288, 8, 8), (384, 276, 9, 7), (396, 272, 8, 1.5)], [(360, 270, -14, 9), (374, 252, -16, 10), (384, 238, -16, 1)], [(366, 284, -16, 9), (384, 270, -18, 8), (394, 262, -18, 1)])):
        V.leaf(f"frond{i}", "body", L, GREEN, 0.5, surface="skin")


def add_tail(b, V):
    """The cloud: one mesh of its own, so that it is soft all through. It goes with the body: the tail's own joint stands too far
    off, and swung about it the cloud came away."""
    w = lambda n, L: V.flesh(n, "body", L, CREAM, seg=26, surface="fur"); w("cloud", [(384, 176, 0, 46), (390, 202, 0, 50), (398, 236, 0, 43), (408, 268, 0, 40), (424, 296, 0, 35), (436, 306, 0, 30)]); b.add("cloudtop", ball(V.at(386, 186, 0), np.array((54, 48, 54)) * q, V.E, Z), CREAM, "body", surface="fur")
    w("lap0", [(420, 288, 6, 32), (446, 298, 8, 26), (472, 290, 8, 17), (490, 280, 8, 9), (504, 269, 6, 1)]); w("lap1", [(424, 286, -6, 28), (452, 274, -8, 17), (472, 262, -8, 13.5), (483, 244, -8, 11), (478, 228, -8, 7), (464, 223, -8, 1)]); w("lap2", [(416, 304, -2, 30), (442, 318, -4, 20), (464, 318, -4, 12), (482, 308, -4, 1)]); w("root", [(372, 296, 0, 20), (396, 302, 0, 30), (420, 300, 0, 32)])
    b.paint(lambda P: 0.75 * np.maximum(smoothstep(250, 335, V.pic(P)[1]), smoothstep(0, -46 * q, P @ V.N - V.K(V.pic(P)[0]) * q)), CREAMDK); b.build(voxel=0.0068, smooth=4, name="cloud", surface="fur", band=0.004, wband=0.03)


def add_coat(b, V):
    E = lambda n, X, Y, d, r, a=0.0, c=CREAM, t="body": V.lump(n, t, X, Y, d, r, c, a, surface="fur")
    for s in (1, -1):                                   # what hangs on the far side is the near side's double, a little lower
        o = lambda d: d if s > 0 else -d; n = "n" if s > 0 else "f"; e = 0 if s > 0 else 4
        E(n + "breast", 254, 342 + e, o(26), (30, 48, 24), -20); E(n + "side", 296, 340 + e, o(24), (44, 26, 24), 8); E(n + "hip", 346, 342 + e, o(22), (46, 20, 22), 6)
        for i, (X, Y, r, a, d) in enumerate(((388, 336, (33, 9.5, 12), -4, 26), (366, 354, (37, 11.5, 13), 5, 34), (332, 370, (40, 12.5, 14), 7, 38), (306, 386, (37, 13, 14), 6, 42), (260, 384, (12, 27, 13), 38, 46), (258, 280, (24, 11, 10), -40, 30), (270, 295, (27, 12, 10), -4, 34))):
            E(f"{n}leaf{i}", X, Y + e, o(d), r, a, CREAM if i % 2 == 0 else "#E9E4D2")
    E("throat", 213, 324, 6, (27, 47, 34), -20); E("paw", 206, 374, 14, (23, 16, 18), -30); E("pawb", 214, 374, -20, (22, 15, 16), -20); E("tuft0", 217, 276, 12, (8.5, 26, 9), -4); E("tuft1", 226, 288, 18, (7, 20, 8), 12); E("tuft2", 214, 288, -14, (8, 24, 9), 6); E("bed", 300, 356, 0, (80, 22, 40), 0)


def add_head(b, V, H):
    """The head in its own axes: a flat broad muzzle, green above and pale below."""
    r = lambda *p: np.array(p) * q; b.add("skull", H.ball(0, 0, 0, r(42, 40, 36)), GREEN, "head"); b.add("snout", H.tube([(0, 10 * q, -8 * q, 36 * q), (0, 44 * q, -12 * q, 29 * q), (0, 72 * q, -12 * q, 25 * q), (0, 90 * q, -14 * q, 21 * q)], seg=26), GREEN, "head"); b.add("nose", H.ball(0, 80 * q, 4 * q, r(25, 22, 18)), GREEN, "head")
    b.add("lip", H.ball(0, 92 * q, -30 * q, r(24, 16, 15)), PALE, "head"); b.add("chops", H.ball(0, 56 * q, -28 * q, r(35, 38, 20)), PALE, "head"); b.add("cheek", H.ball(0, 14 * q, -22 * q, r(42, 38, 22)), PALE, "head")
    def green(P):
        s, f, z = (v / q for v in H.back(P)); return smoothstep(-1.5, 1.5, z + 3 + 0.30 * np.abs(f - 52) * (f < 80) * 0.6 - 9 * np.exp(-((f - 52) / 14) ** 2) - np.where(np.abs(f + 4) < 26, -8 * np.exp(-((f + 4) / 15) ** 2), 0))
    b.paint(lambda P: 1 - green(P), PALE, on=["skull", "snout", "nose"]); b.paint(lambda P: green(P), GREEN, on=["cheek"]); b.paint(lambda P: 0.6 * smoothstep(-22 * q, -46 * q, H.back(P)[2]), PALEDK, on=["chops", "cheek", "lip", "snout"])
    J = lambda n, p, rr, c=CREAM, **kw: b.add(n, outward(H.ball(*(np.array(p, float) * q), r(*rr))), c, "head", **{"fuse": False, "surface": "fur", **kw})
    J("jaw", (0, 34, -42), (34, 51, 17)); J("beard", (0, 62, -63), (15, 17, 14)); J("cap", (0, -4, 32), (32, 34, 22)); J("cap1", (0, 18, 28), (22, 22, 17))
    # the wig closes round the nape, so that the neck goes up into hair from behind too
    for i, (X, Y, d, rr, a) in enumerate(((186, 232, -20, (13, 30, 12), 8), (174, 238, -28, (13, 32, 12), 2), (194, 240, -8, (11, 27, 13), 12), (190, 244, 10, (12, 28, 12), 8), (160, 246, -32, (12, 32, 11), 0))):
        V.lump(f"nape{i}", "head", X, Y, d, rr, CREAM if i % 2 == 0 else "#E9E4D2", a, surface="fur")
    for s in (1, -1):
        J(f"pouch{s}", (s * 27, 44, -26), (12, 15, 13), PALE, surface="skin"); lk = lambda n, L, c, f=0.6: lock(b, f"{n}{s}", spline([H(s * x * q, y * q, z * q) for x, y, z, w in L], per=3), np.maximum(spline([(i, p[3], 0) for i, p in enumerate(L)], per=3)[:, 1], 0.6) * q, H.S, c, "head", f=f, fuse=False, seg=14)
        lk("wig", [(8, 4, 40, 17), (30, -14, 36, 21), (46, -30, 8, 24), (50, -38, -32, 23), (48, -40, -66, 19), (46, -40, -86, 6)], CREAM); lk("wig1", [(4, -20, 34, 18), (26, -40, 26, 21), (38, -58, -4, 22), (40, -66, -36, 18), (38, -68, -58, 4)], "#E9E4D2"); lk("whisker", [(40, -14, -8, 5), (48, -16, -34, 9), (50, -18, -62, 9), (48, -20, -78, 2)], PALEDK)
        L = [(26, 30, 4, 5.5), (29, 34, 18, 9), (33, 24, 31, 11), (38, 6, 32, 11.5), (43, -8, 20, 10), (45, -8, 2, 8), (44, -2, -8, 3)]; b.add(f"curl{s}", outward(tube([H(s * x * q, y * q, z * q) for x, y, z, w in L], np.array([p[3] for p in L]) * q, seg=16, per=7)), GOLD, "head", fuse=False, surface="shell")


def drampa(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 262, 420, slope=-0.66); H = Head(V, V.at(116, 262, 10), 66, 0); add_head(b, V, H); face = b.skin(0.0074); add_body(b, V); tree = b.skin(0.0084); add_coat(b, V)
    V.marks("spot", "body", tree, [(oval(350, 292, 4.5, 9, -0.4 * 57), PALE), (oval(345, 311, 5.5, 10.5), PALE), (oval(360, 309, 4, 9.5, -8), PALE)], d=80, lift=1.2); V.marks("spotb", "body", tree, [(oval(350, 292, 4.5, 9, -20), PALE), (oval(345, 311, 5.5, 10.5), PALE)], d=0, lift=1.2, out=-V.N)
    for s in (1, -1):
        p = H(s * 11 * q, 94 * q, 9 * q); d = H.way(s * 0.45, 1, 0.25); h = face.ray_cast(Vector(p + d * 0.1), Vector(-d)); c = np.array(h[0]) if h[0] is not None else p; b.add(f"nostril{s}", outward(ball(c, np.array((2.4, 1.2, 3.6)) * q, unit(*np.cross(Z, d)), Z, sub=2)), INK, "head", fuse=False, surface="skin")
    b.build(voxel=0.008, smooth=4, band=0.0044, wband=0.09); E = []
    for s in (1, -1):
        d = H.way(s * 1, 0.42, 0.05); h = face.ray_cast(Vector(H(0, 13 * q, 5 * q) + d * 0.2), Vector(-d)); c = np.array(h[0]); b.add(f"ball{s}", outward(ball(c - d * 3 * q, np.array((11.5, 9, 11.5)) * q, unit(*np.cross(Z, d)), Z, sub=3)), GREENDK, "head", fuse=False, surface="skin"); E.append((c, d))
    from mathutils.bvhtree import BVHTree
    W, F = [], []
    for p in b.k.parts:
        F += [[i + len(W) for i in f] for f in p["F"]]; W += [tuple(v) for v in p["V"]]
    hy.gaze(b, BVHTree.FromPolygons(W, F), E, (9.6 * q, 9.6 * q), so.oval(1, 1, n=18), [(None, PINK, None), (so.oval(0.78, 0.5, (0.0, -0.4)), "#F6C4D8", None), (so.oval(0.22, 0.2, (-0.3, 0.42)), "#FFFFFF", None)], PINKDK, brow=(0.2, 0.3), rim=1.1, line=0.3, fine=0.012, base=0.001, shut=PINK)
    add_tail(b, V); k.export(out)


if __name__ == "__main__":
    drampa(*args())
