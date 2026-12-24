# Graveler sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/graveler.py -- <the export's Graveler.glb> <out.glb>
# Held to the games' own 3D picture in its pixels (grotle.py's Photo): one great boulder with a face, pale grey-green: a domed
# brow edged above with blocks that stand out like a hairline, a heavy scowl over two sharp white eyes, a stone lip over a
# broad pink mouth; knobs of rock over its crown and back; two thick arms flung out from its shoulders to square hands of
# three blunt fingers, two smaller ones folded before its belly with their fists nearly together, and two stub feet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, facets, boxy, srgb, inside, smoothstep, unit, on_ell, outward, sibling, args

sv = sibling("staravia"); pr, g, Bird, ramp, so = sv.pr, sv.g, sv.Bird, sv.ramp, sv.so
STONE, STONEDK, STONELT, CLEFT = "#999E8E", "#73776B", "#B9BEAC", "#595D53"
PINK, INK, WHITE = "#DF7D78", "#23241F", "#EEF1F0"

M = g.Photo(10, 5, 0.0031, 250, 488)
C, CR = np.array([0, 0.0, 0.335]), np.array([0.315, 0.29, 0.3])


def block(p, q, w, t, up):
    """A squared block of stone from p to q, w wide and t thick, its flat side toward up."""
    p, q = np.array(p, float), np.array(q, float); d = unit(*(q - p)); n = np.array(up, float); n = unit(*(n - d * (n @ d))); s = np.cross(d, n)
    V, F = ell((0, 0, 0), (w / 2, t / 2, np.linalg.norm(q - p) / 2), deform=boxy(7), sub=4); V[:, 0] *= 1 - 0.12 * V[:, 2] / np.linalg.norm(q - p)
    return outward((V @ np.stack([s, n, d], 1).T + (p + q) / 2, F))


def add_body(b):
    b.add("ball", ell(C, CR, deform=facets(24, 0.9, 5, keep_front=0.35, depth=(0.88, 1.0))), STONE, "body")
    b.add("dome", ell((0, -0.115, 0.42), (0.205, 0.19, 0.165)), STONE, "body")
    b.add("lip", ell((0, -0.262, 0.252), (0.158, 0.056, 0.045), deform=boxy(2.6)), STONE, "body")
    b.add("chin", ell((0, -0.215, 0.18), (0.14, 0.08, 0.055)), STONE, "body")
    rs = np.random.RandomState(8)
    for i, (d, r) in enumerate((((0.1, 0.0, 1), 0.075), ((-0.35, 0.05, 1), 0.08), ((0.5, 0.15, 0.9), 0.082), ((-0.1, 0.5, 0.9), 0.09), ((0.35, 0.8, 0.6), 0.085), ((-0.5, 0.7, 0.55), 0.09), ((0.0, 1, 0.25), 0.085), ((0.7, 0.7, 0.1), 0.08), ((-0.75, 0.6, -0.05), 0.085), ((0.25, 0.9, -0.3), 0.08), ((-0.3, 0.9, -0.35), 0.075), ((0.9, 0.2, -0.3), 0.07), ((-0.9, 0.15, -0.35), 0.07))):
        p, n = on_ell(C, CR, d); b.add(f"knob{i}", ell(p - n * r * 0.28, (r, r * 0.95, r * 0.85), rot=tuple(rs.uniform(-40, 40, 3)), deform=facets(9, 0.9, 30 + i, depth=(0.78, 0.97))), STONE, "body")


def add_hair(b, t):
    """The blocks round the brow, each lying along the stone from the dome's edge outward."""
    for i, (p, q, w) in enumerate((((205, 342), (186, 306), 0.074), ((241, 335), (250, 294), 0.08), ((266, 340), (286, 311), 0.066), ((277, 356), (302, 336), 0.062), ((189, 356), (160, 330), 0.076), ((184, 378), (153, 366), 0.066), ((281, 378), (310, 368), 0.056))):
        a, n = M.hit(t, *p); e, m = M.hit(t, *q); u = unit(*(n + m)); b.add(f"hair{i}", block(a + n * 0.004, e + m * 0.02, w, 0.052, u), STONE, "body")


def add_scowl(b, t):
    for i, L in enumerate(([(240, 391), (257, 382), (283, 369)], [(226, 393), (209, 386), (184, 374)])):
        P = [np.add(*[q * k for q, k in zip(M.hit(t, X, Y - 11), (1, 0.006))]) for X, Y in L]; b.add(f"scowl{i}", tube(P, [0.03, 0.036, 0.028]), STONE, "body")


def add_arms(b):
    A = [(0.17, 0.0, 0.445), (0.27, -0.02, 0.47), (0.37, -0.045, 0.425), (0.445, -0.085, 0.34), (0.48, -0.115, 0.265)]
    b.add("arm", tube(A, [0.12, 0.105, 0.082, 0.085, 0.066]), STONE, "arm{s}", mirror=True)
    b.add("elbow", ell((0.385, -0.05, 0.42), (0.085, 0.082, 0.078), rot=(20, 30, 0), deform=facets(9, 0.9, 71, depth=(0.8, 0.97))), STONE, "arm{s}", mirror=True)
    b.add("fore", ell((0.452, -0.095, 0.325), (0.09, 0.086, 0.098), rot=(10, 25, 20), deform=facets(8, 0.8, 72, depth=(0.82, 0.98))), STONE, "arm{s}", mirror=True)
    b.add("palm", ell((0.488, -0.125, 0.225), (0.074, 0.058, 0.07), rot=(0, 20, 0), deform=boxy(3.2)), STONE, "arm{s}", mirror=True)
    for i, (p, q, w) in enumerate((((0.52, -0.13, 0.245), (0.625, -0.15, 0.225), 0.07), ((0.5, -0.135, 0.2), (0.565, -0.175, 0.1), 0.072), ((0.46, -0.14, 0.215), (0.385, -0.2, 0.135), 0.072))):
        b.add(f"finger{i}", block(p, q, w, 0.066, (0.2, -1, 0.35)), STONE, "arm{s}", mirror=True)
    B = [(0.235, -0.1, 0.235), (0.255, -0.215, 0.19), (0.19, -0.3, 0.16), (0.105, -0.325, 0.152)]
    b.add("small", tube(B, [0.09, 0.085, 0.07, 0.055]), STONE, "lowArm{s}", mirror=True)
    b.add("smallelbow", ell((0.25, -0.2, 0.19), (0.082, 0.085, 0.08), deform=facets(8, 0.9, 73, depth=(0.8, 0.97))), STONE, "lowArm{s}", mirror=True)
    for i, (p, q, w) in enumerate((((0.105, -0.335, 0.175), (0.03, -0.35, 0.178), 0.046), ((0.105, -0.335, 0.135), (0.038, -0.35, 0.125), 0.05))):
        b.add(f"smallfinger{i}", block(p, q, w, 0.055, (0, -1, 0.1)), STONE, "lowArm{s}", mirror=True)
    for i, x in enumerate((0.075, 0.13, 0.185)):
        b.add(f"toe{i}", ell((x, -0.115 + 0.25 * abs(x - 0.12), 0.038), (0.032, 0.06, 0.038), deform=boxy(3.4)), STONE, "leg{s}", mirror=True)
    b.add("foot", ell((0.128, -0.02, 0.065), (0.092, 0.115, 0.065), deform=boxy(2.8)), STONE, "leg{s}", mirror=True)


def add_chips(b, t):
    """Flat chips of stone set in the skin, and the dark clefts between the great knobs."""
    for i, (d, r) in enumerate((((0.8, -0.35, 0.45), 0.05), ((-0.8, -0.3, 0.5), 0.046), ((0.86, -0.1, -0.1), 0.052), ((-0.85, 0.1, 0.1), 0.05), ((0.55, 0.3, 1), 0.05), ((0.5, 0.95, 0.15), 0.055), ((-0.25, 1, 0.55), 0.05), ((0.1, 1, -0.05), 0.05), ((-0.6, 0.9, -0.4), 0.05))):
        p, n = on_ell(C, CR, d); h = t.ray_cast(tuple(p + n * 0.4), tuple(-n))
        if h[0] is not None:
            p = np.array(h[0]); s = unit(*np.cross(n, (0.3, 0.2, 1))); b.add(f"chip{i}", block(p - s * r, p + s * r, r * 1.5, 0.05, n), STONE, "body")


def tones(b):
    b.paint(lambda P: 0.7 * smoothstep(0.32, 0.56, P[:, 2] - 0.35 * P[:, 1]), STONELT)
    b.paint(lambda P: 0.75 * smoothstep(0.26, 0.05, P[:, 2] + 0.12 * (np.abs(P[:, 0]) > 0.36)), STONEDK)
    b.paint(lambda P: 0.2 * smoothstep(0.08, 0.28, P[:, 1]), STONEDK)


EYE = [(-1.0, -0.55), (-0.35, 0.0), (0.35, 0.52), (1.0, 0.98), (1.02, 0.0), (0.85, -0.42), (0.1, -0.72), (-0.6, -0.86)]


def graveler(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); t = b.skin(0.0095, 3); add_hair(b, t); add_scowl(b, t); t = b.skin(0.0095, 3); add_chips(b, t); add_arms(b); tones(b)
    lay = sv.Bust(b, M, t, 0.0, edge=0.004)
    lay([(233, 402), (254, 401), (278, 395), (268, 409), (248, 419), (233, 421)], CLEFT); lay([(233, 405), (253, 404), (271, 399), (262, 409), (246, 415), (233, 417)], PINK)
    b.build(voxel=0.0095, smooth=1, band=0.006, wband=0.04)
    P, F, W = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = M.hit(tree, 258, 388)
    sv.lay_eyes(b, tree, p, unit(*(n * 0.6 + (0.15, -0.6, 0.0))), (0.056, 0.039), EYE, [(None, WHITE, None), (so.oval(0.15, 0.42, (-0.2, -0.22), n=14), INK, None)], INK, brow=(-0.05, 0.6), line=0.34, fine=0.014, rim=1.14, base=0.006, head="body")
    k.export(out)


if __name__ == "__main__":
    graveler(*args())
