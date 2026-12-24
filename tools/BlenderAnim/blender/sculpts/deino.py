# Deino (No. 633) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/deino.py -- <the export's Deino.glb> <out.glb>
# From its two pictures: a small dragon that cannot see for its own hair. A dark mop with one horn standing out of it and the fringe
# down past where the eyes would be, a blue muzzle open in a grin, a ragged mane spotted with rose, and four blunt blue
# legs. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
HAIR, HAIRLT, HAIRDK, BLUE, BLUELT, BLUEDK, ROSE, MOUTH, INK = "#6A5E5E", "#8E8080", "#453A3C", "#5A92CC", "#8EBEEC", "#38618E", "#C03A78", "#E48A90", "#17131A"
B = L_.Short(290, 546, 0.0021, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def deino(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=HAIR: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("neck", T([(236, 300, 0.0), (258, 356, 0.0), (292, 410, 0.0)], [46, 38, 54], 36), "head"); A("chest", ell(at(296, 432, 0.0), (76 * Q, 66 * Q, 74 * Q), sub=5), c=BLUE); A("barrel", T([(300, 436, 0.0), (352, 438, 0.0), (380, 440, 0.0)], [62, 58, 52], 38), c=BLUE); A("skull", ell(at(222, 256, 0.0), (74 * Q, 76 * Q, 70 * Q), sub=5), "head"); A("muzzle", T([(212, 296, 0.0), (174, 300, 0.0), (148, 298, 0.0)], [47, 40, 25], 32), "head", BLUE); A("jaw", T([(220, 316, 0.0), (186, 328, 0.0), (164, 328, 0.0)], [34, 27, 16], 26), "head", BLUE)
    J("horn", T([(240, 196, 0.0), (252, 162, 0.0), (270, 122, 0.0)], [23, 14, 0.9], 24), "head", HAIR, "fur")
    # the fringe: locks that fall over the brow, and more all round
    for i, (p, m, q, r) in enumerate((((204, 198, 0.03), (168, 236, 0.075), (152, 280, 0.06), 26), ((216, 196, 0.06), (196, 244, 0.13), (182, 284, 0.115), 30), ((236, 198, 0.07), (230, 250, 0.15), (206, 290, 0.12), 32), ((256, 206, 0.06), (262, 260, 0.135), (238, 306, 0.105), 32), ((272, 220, 0.03), (290, 270, 0.075), (268, 330, 0.07), 32), ((204, 198, -0.03), (168, 236, -0.075), (152, 280, -0.06), 26), ((216, 196, -0.06), (196, 244, -0.13), (182, 284, -0.115), 30), ((236, 198, -0.07), (230, 250, -0.15), (206, 290, -0.12), 32), ((256, 206, -0.06), (262, 260, -0.135), (238, 306, -0.105), 32), ((272, 220, -0.03), (290, 270, -0.075), (268, 330, -0.07), 32), ((192, 206, 0.0), (152, 236, 0.0), (140, 278, 0.0), 26), ((264, 216, 0.0), (302, 262, 0.0), (286, 326, 0.0), 34))):
        J(f"lock{i}", T([p, m, q], [r * 0.7, r, 1.0], 22), "head", HAIR, "fur")
    # the mane: rags in three rings
    c = np.array(at(288, 420, 0.0)); d = unit(*(np.array(at(306, 452, 0.0)) - np.array(at(256, 356, 0.0))))
    for j, (o, r, n_, w) in enumerate(((0.056, 82, 14, 0.066), (0.022, 88, 13, 0.062))): shag(J, f"mane{j}", c + d * o, d, r * Q, n_, w, "body", HAIR, lift=1.0, seed=j + 1)
    A("maneb", ell(c + d * 0.012, (92 * Q, 88 * Q, 66 * Q), sub=5))
    for t, x, y, d_, bn, w in (("a", 340, 482, 0.105, "legR", 30), ("b", 242, 478, -0.055, "legL", 29), ("c", 402, 470, 0.045, "hindR", 31), ("d", 346, 474, -0.10, "hindL", 29)):
        A("leg" + t, T([(x - 4, y - 34, d_ * 0.8), (x, y + 10, d_), (x - 2, 508 if t != "b" else 502, d_)], [w * 1.25, w, w * 1.02], 28), bn, BLUE); g_ = 546 if t != "b" else 540; J("sole" + t, lathe(np.array(at(x - 4, g_, d_ + 0.004)), UP, [(0, 0), (w * 1.12 * Q, 0), (w * 1.16 * Q, 6 * Q), (w * 1.02 * Q, 30 * Q), (0, 32 * Q)], seg=32), bn, BLUE, "scales")
    shag(J, "tail", at(404, 414, -0.02), E * 0.9 + UP * 0.35, 14 * Q, 7, 0.06, "tail", BLUE, lift=1.0, seed=8); A("tailb", T([(376, 426, -0.01), (410, 410, -0.02)], [28, 17], 24), "tail", BLUE)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    for O in ([(294, 402), (312, 398), (330, 412), (322, 430), (304, 432), (290, 420)], [(268, 432), (276, 426), (280, 440), (272, 444)], [(318, 362), (334, 366), (326, 376)], [(214, 424), (224, 420), (226, 442), (216, 448)], [(352, 408), (364, 416), (356, 430), (346, 420)]): b.paint(lambda P, O=O: smoothstep(1.3, -1.3, U.apart(X(P), O)), ROSE, on=["maneb", "neck"])
    OP = [(146, 318), (178, 314), (208, 304), (236, 296), (230, 322), (204, 338), (170, 338)]; b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), OP)), MOUTH, on=["muzzle", "jaw", "skull"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.14, dep(P)), BLUEDK, on=["barrel", "leg", "chest"]); b.paint(lambda P: 0.4 * smoothstep(480, 540, X(P)[:, 1]), BLUEDK, on=["leg"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.034)
    # its eyes are never seen: every state is the two marks of its nose
    NS = [(np.array(at(140, 290, 0.0)), unit(*(-E * 0.80 + N * s * 0.55 + UP * 0.25))) for s in (1, -1)]; k.eye_states(lambda state: [k.decal(p, n, (0.006, 0.0045), BLUEDK, eps=0.003, rings=4, segs=20) for p, n in NS]); k.export(out)


if __name__ == "__main__":
    deino(*args())
