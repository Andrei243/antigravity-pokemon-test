# Walrein (No. 365) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/walrein.py -- <the export's Walrein.glb> <out.glb>
# From its two pictures: an ice breaker in a wig. A blue walrus with its head thrown back and roaring, two tusks as long as
# its neck, a mane that is all frozen crumbs, two white rings at the collar and one flipper planted before it. In the
# picture's pixels (560) on latias.py's shortened Board, turned toward the viewer.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, MANE, MANEDK, TUSK, MOUTH, TONGUE, YELLOW, INK = "#5CA6CE", "#96D0EC", "#34749C", "#F4F6FA", "#C2CCDA", "#F4E6B0", "#6E2230", "#E8808A", "#F6D44C", "#17131A"
B = L_.Short(275, 548, 0.0019, 0.8); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def crumbs(b, n, c, r, count, size, bone, seed):
    """A clump of the mane: a ball with little cubes frozen all over it, one loose piece."""
    rs = np.random.RandomState(seed); V, F = [], []; ga = math.pi * (3 - math.sqrt(5)); c = np.array(c); v, f = outward(ell(c, (r * 0.95,) * 3, sub=4)); V.append(np.array(v)); F.append(np.array(f)); m = len(v)
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count; h = math.sqrt(1 - z * z); d = np.array([h * math.cos(ga * i), h * math.sin(ga * i), z]); s = unit(*np.cross(d, rs.randn(3))); t = np.cross(d, s); e = size * (0.85 + 0.4 * rs.rand()); o = c + d * r * 0.98; v, f = hull([o + s * e * a + t * e * u + d * e * w for a in (-1, 1) for u in (-1, 1) for w in (-0.8, 1.05)], merge=1); V.append(np.array(v)); F += [tuple(int(j) + m for j in q) for q in f]; m += len(v)
    F0 = [tuple(int(j) for j in q) for q in F[0]] + F[1:]; T3 = [t for q in F0 for t in ([q] if len(q) == 3 else [(q[0], q[j], q[j + 1]) for j in range(1, len(q) - 1)])]; b.add(n, (np.vstack(V), np.array(T3)), MANE, bone, fuse=False, surface="fur")


def walrein(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("trunk", T([(150, 300, 0.0), (190, 360, 0.0), (250, 398, 0.0), (330, 424, 0.0), (388, 436, 0.0)], [66, 92, 106, 92, 60], 48)); A("neck", T([(128, 196, 0.0), (134, 246, 0.0), (150, 310, 0.0)], [46, 56, 72], 40), "head"); A("skull", ell(at(132, 146, 0.0), (52 * Q, 50 * Q, 38 * Q), sub=5), "head", MANE); A("jaw", ell(at(116, 206, 0.02), (42 * Q, 40 * Q, 22 * Q), sub=5), "head"); A("lip", ell(at(112, 152, 0.035), (40 * Q, 36 * Q, 22 * Q), sub=5), "head", MANE)
    J("nose", ell(at(100, 136, 0.075), (20 * Q, 17 * Q, 15 * Q), sub=4), "head", BLUE)
    for i, L in enumerate(([(132, 164, 0.10), (134, 208, 0.13), (127, 266, 0.13)], [(74, 156, 0.035), (62, 200, 0.055), (46, 250, 0.055)])):
        J(f"tusk{i}", T(L, [14, 12, 1.2], 20), "head", TUSK, "shell")
    crumbs(b, "maneA", at(202, 178, 0.035), 58 * Q, 60, 0.0185, "head", 1); crumbs(b, "maneB", at(262, 226, -0.02), 60 * Q, 60, 0.0185, "head", 2); crumbs(b, "maneC", at(72, 174, -0.055), 42 * Q, 38, 0.0165, "head", 3); crumbs(b, "maneD", at(190, 190, -0.09), 58 * Q, 54, 0.0185, "head", 4); crumbs(b, "maneE", at(250, 246, 0.055), 44 * Q, 40, 0.017, "head", 5); crumbs(b, "maneF", at(82, 226, -0.075), 34 * Q, 30, 0.0155, "head", 6)
    def flip(n, P, R, bn, f=0.5):
        sibling("hydreigon").B = B; Zq = [at(*p) for p in P]; A(n, sibling("hydreigon").squash(tube(Zq, [r * Q for r in R], seg=28, per=9), Zq, f), bn)
    flip("legR", [(268, 408, 0.13), (300, 456, 0.19), (330, 500, 0.21), (366, 540, 0.215)], (60, 50, 34, 11), "legR", 0.72); flip("legL", [(136, 420, -0.09), (108, 470, -0.12), (74, 518, -0.12), (64, 530, -0.12)], (48, 44, 28, 12), "legL", 0.7); flip("hind", [(396, 444, 0.05), (404, 482, 0.07), (372, 512, 0.09), (344, 522, 0.10)], (54, 34, 22, 9), "tail", 0.75)
    for n, O, d in (("flukeA", [(392, 384), (424, 366), (450, 338), (474, 328), (500, 344), (520, 376), (480, 396), (446, 416), (410, 424)], 0.0), ("flukeB", [(370, 380), (392, 344), (420, 326), (450, 324), (446, 350), (420, 384), (394, 402)], -0.06)):
        W1 = [(430, 416), (462, 330), (472, 330), (446, 412)] if n == "flukeA" else [(398, 400), (424, 322), (434, 322), (412, 392)]; pad(b, B, n, O, lambda u, v, d=d: d - 0.61 * B.k * (u - B.X0) * B.q, BLUE, "tail", thick=0.04, fields=[(W1, MANE)])
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    HD = ["neck", "jaw", "skull", "lip"]; OP = [(86, 176), (110, 172), (140, 174), (146, 190), (136, 206), (116, 212), (94, 206), (82, 192)]; b.paint(lambda P: 0.45 * smoothstep(0.02, -0.16, dep(P)), BLUEDK, on=["trunk", "neck", "leg", "hind"]); b.paint(lambda P: 0.45 * smoothstep(440, 520, X(P)[:, 1]), BLUEDK, on=["trunk"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 206) / 50) ** 2 - ((X(P)[:, 1] - 352) / 22) ** 2) * (dep(P) > 0.05), BLUELT, on=["trunk"])
    for y0 in (286, 336):
        b.paint(lambda P, y0=y0: smoothstep(7.5, 5.5, np.abs(X(P)[:, 1] - y0 + 0.34 * np.maximum(X(P)[:, 0] - 150, 0) * (1 if y0 > 300 else 0.8))) * (X(P)[:, 1] < 352), MANE, on=["neck", "trunk"])
    b.paint(poly(OP, 0.0), MOUTH, on=HD); b.paint(poly([(96, 200), (112, 194), (134, 198), (126, 208), (108, 210)], 0.0), TONGUE, on=HD)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(94, 130), (98, 134)], [(106, 129), (108, 134)]], 0.0, "head", 0.0022)
    b.build(voxel=0.007, smooth=4, band=0.0035, wband=0.036)
    EYE = [(-1.0, -0.1), (-0.3, 0.6), (0.6, 0.85), (1.0, 0.4), (0.6, -0.6), (-0.3, -0.8)]
    def look(u, v):
        c = np.tile(srgb(YELLOW), (len(u), 1)); c[np.hypot((u + 0.05) / 0.2, v / 0.45) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(146, 134, 0.0), N * 0.86 + E * 0.2 + UP * 0.45), (at(98, 130, -0.02), N * 0.62 - E * 0.7 + UP * 0.35)], (0.025, 0.0165), EYE, look, MANE, rimwide=1.16, cut=(0.2, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    walrein(*args())
